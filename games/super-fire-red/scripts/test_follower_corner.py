"""Capture a real field step and corner with a disposable, instrumented GBA build.

Pass the path of a *disposable* build already configured with agbcc. This script
replaces its main.c, overworld.c and party_follower.c. The game checkout is read
only. To compare a previous implementation, pass --source and --baseline.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
from unittest.mock import patch

import test_dewford_journey as journey


PROBE = """
    // Record every distinct remaining distance during the turn, relative to
    // the player. The screenshot request reaches mGBA before the next VBlank.
    if (sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6)
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        u8 *sample = &gPilotResult[24 + 5 * remaining];
        struct Sprite *player = &gSprites[gPlayerAvatar.spriteId];
        sample[0] = 1;
        sample[1] = sprite->x - player->x;
        sample[2] = sprite->y - player->y;
        sample[3] = sprite->sPose >> 5;
        sample[4] = sprite->oam.matrixNum;
        if (remaining % 2 == 0)
            gPilotShot = 1 + remaining;
    }
"""


def run(build, source, out, baseline=False, icon=False):
    if build.resolve() == journey.GAME.resolve() or not (build / 'Makefile').is_file():
        raise ValueError('Expected a disposable, preconfigured build')
    out.mkdir(exist_ok=True, parents=True)
    map_id = 'MAP_HOENN_DEWFORD_TOWN'
    steps = [('RIGHT', 'POS', map_id, x, 7, 0) for x in (3, 4, 5)]
    steps.append(('UP', 'POS', map_id, 5, 6, 0))
    setup = journey.SETUP.replace('SPECIES_BLASTOISE', 'SPECIES_CHARMANDER' if icon else 'SPECIES_PIKACHU')
    with patch.object(journey, 'SETUP', setup):
        journey.instrument(build, steps, (map_id, 2, 7))
    main = build / 'src/main.c'
    main.write_text(journey.replace_once(main.read_text(), 'if (step->shot) gPilotShot = step->shot;', ''))
    anchor = '    sprite->invisible = FALSE;'
    (build / 'src/party_follower.c').write_text(journey.replace_once(source.read_text(), anchor, anchor + PROBE))
    with (out / 'build.log').open('w') as log:
        subprocess.run(['make', '-j4'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    runner = build / 'capture-corner'
    subprocess.run(['gcc', '-O2', str(journey.GAME / 'scripts/region_pilot_smoke.c'),
                    '-o', str(runner), '-lmgba', '-lpng'], check=True)
    symbols = {p[2]: p[0] for line in subprocess.check_output(
        ['arm-none-eabi-nm', 'pokefirered.elf'], cwd=build, text=True).splitlines()
        if len(p := line.split()) == 3}
    for old in out.glob('corner-case1-step*.png'):
        old.unlink()
    result = subprocess.check_output([str(runner), str(build / 'pokefirered.gba'), str(out / 'corner'), '1',
        *['0x' + symbols[k] for k in ('gPilotCase', 'gPilotStage', 'gPilotResult', 'gPilotKeys', 'gPilotShot')]],
        timeout=60, text=True)
    row = bytes.fromhex(re.search('case=1 stage=3 text=([0-9a-f]+)', result)[1])
    assert row[:2] == bytes([5, 0]) and row[4:8] == bytes([5, 6, 0, 0]), row[:8]
    samples = {}
    for i in range(17):
        seen, dx, dy, pose, flip = row[24 + 5*i:29 + 5*i]
        if seen:
            samples[i] = [(dx+128)%256-128, (dy+128)%256-128, pose, flip]
    (out / 'motion.json').write_text(json.dumps(samples, indent=2))
    print(samples)
    assert not journey.ACTIVE and set(range(16)) <= samples.keys()
    for i in range(16):
        if i % 2 == 0:
            assert (out / f'corner-case1-step{i}.png').stat().st_size > 0
        if icon:
            rise = int(not baseline and 9 <= i <= 14)
            flip = 0 if baseline and i <= 4 else 8
            assert samples[i] == [-i, 22 - i - rise, int(0 < i <= 8), flip], (i, samples[i])
            continue
        rise = int(4 <= i <= 12) if baseline else int(2 <= i <= 14) + int(6 <= i <= 10)
        facing = [1, 0] if i <= (0 if baseline else 4) else [2, 8]
        assert samples[i] == [-i, 24 - i - rise, *facing], (i, samples[i])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--source', type=Path, default=journey.GAME / 'src/party_follower.c')
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--icon', action='store_true', help='Check the two-frame Charmander icon')
    args = parser.parse_args()
    run(args.build.resolve(), args.source, args.out.resolve(), args.baseline, args.icon)
