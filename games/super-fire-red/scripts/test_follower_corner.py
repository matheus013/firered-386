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
        sample[3] = (sprite->sPose >> 5) & 3;
        sample[4] = sprite->oam.matrixNum;
        if (remaining % 2 == 0)
            gPilotShot = 1 + remaining;
    }
"""


GREETING_PROBE = """
    if (sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6 && !remaining)
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        u8 i = gPilotResult[23]++;
        if (i < 80)
        {
            gPilotResult[24 + i] = sprite->y - gSprites[gPlayerAvatar.spriteId].y;
            if ((i % 2) == 0)
                gPilotShot = i + 1;
        }
    }
"""


IDLE_PROBE = """
    if (sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6 && !remaining)
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        u8 i = gPilotResult[23]++;
        if (i < 160 && !(i & 1))
        {
            gPilotResult[24 + i / 2] = ((sprite->sPose >> 5) & 3) | sprite->oam.matrixNum;
            if (i == 60 || i == 106 || i == 122 || i == 138 || i == 156)
                gPilotShot = i + 1;
        }
    }
"""


TWIRL_PROBE = GREETING_PROBE.replace(
    'sprite->y - gSprites[gPlayerAvatar.spriteId].y;',
    '((24 - (sprite->y - gSprites[gPlayerAvatar.spriteId].y)) << 4)\n'
    '                | ((sprite->sPose >> 5) & 3) | sprite->oam.matrixNum;')


PEEK_PROBE = TWIRL_PROBE.replace(
    '((24 - (sprite->y - gSprites[gPlayerAvatar.spriteId].y)) << 4)',
    '(((sprite->x - gSprites[gPlayerAvatar.spriteId].x) & 15) << 4)\n'
    '                | ((24 - (sprite->y - gSprites[gPlayerAvatar.spriteId].y)) << 2)').replace(
    '((sprite->sPose >> 5) & 3) | sprite->oam.matrixNum',
    '(sprite->oam.matrixNum ? 3 : ((sprite->sPose >> 5) & 3))')


DIRECTIONS = {'north': ('UP', 0, -1), 'south': ('DOWN', 0, 1),
              'east': ('RIGHT', 1, 0), 'west': ('LEFT', -1, 0)}


def bound_probe(x, y, dx, dy):
    # One byte per frame: signed local x, vertical offset biased by five, facing.
    return GREETING_PROBE.replace('sLeaderX == MAP_OFFSET + 5', f'sLeaderX == MAP_OFFSET + {x}').replace(
        'sLeaderY == MAP_OFFSET + 6', f'sLeaderY == MAP_OFFSET + {y} && sprite->sTrailX == MAP_OFFSET + 5').replace(
        'sprite->y - gSprites[gPlayerAvatar.spriteId].y;',
        f'(((sprite->x - gSprites[gPlayerAvatar.spriteId].x + {16*dx}) & 7) << 5)\n'
        f'                | (((sprite->y - gSprites[gPlayerAvatar.spriteId].y + {16*dy - 3}) & 7) << 2)\n'
        '                | (sprite->oam.matrixNum ? 3 : ((sprite->sPose >> 5) & 3));')


GRASS = ['bulbasaur', 'ivysaur', 'venusaur'] + ['chikorita', 'bayleef', 'meganium', 'treecko', 'grovyle', 'sceptile']
FIRE = ['charmander', 'charmeleon'] + ['cyndaquil', 'quilava', 'typhlosion', 'torchic', 'combusken', 'blaziken']
WATER = ['squirtle', 'wartortle', 'blastoise'] + ['totodile', 'croconaw', 'feraligatr', 'mudkip', 'marshtomp', 'swampert']
STARTERS = GRASS + FIRE + WATER + ['charizard']
FAMILIES = 'togepi togetic pichu raichu cleffa clefable igglybuff eevee vaporeon jolteon flareon espeon umbreon'.split()
ROUTE_FAMILIES = 'rattata raticate pidgeotto sentret furret poochyena mightyena zigzagoon linoone sandshrew sandslash persian'.split()
GARDEN = 'oddish gloom vileplume bellossom bellsprout weepinbell victreebel hoppip skiploom jumpluff sunkern sunflora lotad lombre ludicolo seedot nuzleaf shiftry cacnea cacturne'.split()
BUGS = 'caterpie metapod butterfree weedle kakuna beedrill wurmple silcoon beautifly cascoon dustox'.split()
SPIDERS = ["spinarak", "ariados"]
LADYBUGS = ["ledyba", "ledian"]
SKATERS = ["surskit", "masquerain"]
MUSHROOMS = ["paras", "parasect"]
MOTHS = ["venonat", "venomoth"]
WINGED_BUGS = LADYBUGS + ["masquerain", "venomoth", "butterfree", "beedrill", "beautifly", "dustox"]
TWIRL = SPIDERS + MUSHROOMS + [name for name in BUGS + MOTHS + SKATERS if name not in WINGED_BUGS] + GARDEN + ['cleffa', 'clefable', 'igglybuff', 'clefairy', 'jigglypuff', 'wigglytuff']
SPAR = ['machop', 'machoke', 'poliwrath', 'cubone']
WADDLERS = ["togepi", "psyduck", "slowpoke", "slowbro", "seel"]
POUNCERS = [n for n in ROUTE_FAMILIES if n != "pidgeotto"] + ["eevee", "vaporeon", "jolteon", "flareon", "espeon", "umbreon", "meowth", "nidoran_f", "nidoran_m", "nidorino"]
BIRDS = ["pidgeotto", "pidgey", "pidgeot", "fearow", "spearow"]
GLIDE = WINGED_BUGS + ["togetic", "lapras", "omanyte", "kabuto", "voltorb"]
HOPPERS = ["pichu", "raichu", "pikachu", "chansey", "kangaskhan", "doduo"]

def regional_species():
    constants = (journey.GAME / 'include/constants/species.h').read_text()
    names = [name.lower() for name, number in re.findall(
        r'^#define SPECIES_(\w+)\s+(\d+)', constants, re.M)
        if 1 <= int(number) <= 411 and not 252 <= int(number) <= 276]
    assert len(set(names)) == 386
    return names


BANKS = {
    'regional-pack': regional_species(),
    'new-starters': [name for group in (GRASS, FIRE, WATER) for name in group[-6:]],
    'families': FAMILIES,
    'routes': ROUTE_FAMILIES,
    'garden': GARDEN,
    'bugs': BUGS,
    'ladybugs': LADYBUGS,
    'spiders': SPIDERS,
    'moths': MOTHS,
    'mushrooms': MUSHROOMS,
    'skaters': SKATERS,
    'field-birds': BIRDS,
    'sparrows': ['spearow', 'fearow'],
}


def check_bound(row, out, species, direction, baseline, glance):
    def pose(x, y):
        return 3 if x > 0 else 2 if x < 0 else int(y < 0)

    _, dx, dy = DIRECTIONS[direction]
    samples = [(((v >> 5) + 4) % 8 - 4, ((v >> 2) & 7) - 5, v & 3) for v in row[24:104]]
    (out / 'motion.json').write_text(json.dumps(samples))
    expected = [(0, 0, pose(dx, dy))] * 80
    if glance:
        for start, sign in [(16, 1), (48, -1)]:
            x, y = -dy*sign, dx*sign
            for i in range(20):
                distance = 0 if baseline else min(i//2, (19-i)//2, 2)
                lift = int(not baseline and i in (2, 3, 4, 15, 16, 17))
                expected[start+i] = (x*distance, y*distance-lift, pose(x, y))
    elif species in BIRDS:
        for start, sign, heights in [(24, 1, [1,2,3,4,5,5,5,4,3,2,1]), (40, -1, [1,2,3,3,3,2,1])]:
            facing = pose(dx, dy) if baseline else pose(-dy*sign, dx*sign)
            for tick, height in enumerate(heights, start):
                expected[tick] = (0, -height, facing)
    elif not baseline and species in GLIDE:
        for i, dist in enumerate([0, 1, 1, 2, 2, 2, 1, 1, 0]):
            for start, sign in ((32, 1), (52, -1)):
                for tick in (start+2*i, start+2*i+1):
                    side = sign if i < 5 else -sign
                    expected[tick] = (-dy*dist*sign, dx*dist*sign-int(2 <= i <= 6), pose(-dy*side, dx*side))
    elif not baseline:
        heights = [0]*3 + [1, 2, 2, 3, 3, 3, 3, 2, 2, 1] + [0]*5
        offsets = [0]*6 + [1]*4 + [2]*8
        for i, (height, dist) in enumerate(zip(heights, offsets)):
            for tick, facing, lift in ((32+i, pose(-dy, dx), height),
                                       (67-i, pose(dy, -dx), max(0, height-1))):
                expected[tick] = (-dy*dist, dx*dist-lift, facing if i < 14 else pose(dx, dy))
    assert row[23] >= 80
    for tick, (actual, target) in enumerate(zip(samples, expected)):
        assert actual == target, (tick, actual, target)
    assert all((out / f'corner-case1-step{i}.png').stat().st_size for i in range(0, 80, 2))
    print('PASS', species, direction, '80 directional offsets and poses')


def run(build, source, out, baseline=False, icon=False, greeting=False, idle=False, hover=False, bird=False, twirl=None, peek=None, spar=None, waddle=None, bound=None, direction="north", glance=False, bank=None):
    if build.resolve() == journey.GAME.resolve() or not (build / 'Makefile').is_file():
        raise ValueError('Expected a disposable, preconfigured build')
    out.mkdir(exist_ok=True, parents=True)
    map_id = 'MAP_HOENN_DEWFORD_TOWN'
    steps = [('RIGHT', 'POS', map_id, x, 7, 0) for x in (3, 4, 5)]
    facing, dx, dy = DIRECTIONS[direction]
    steps.append((facing, 'POS', map_id, 5+dx, 7+dy, 0))
    species = 'SPECIES_MAGNEMITE' if hover else 'SPECIES_PLUSLE' if icon else 'SPECIES_PIKACHU'
    batch = bank in BANKS
    if bank:
        species = 'SPECIES_' + bank.upper()
    if bird:
        species = 'SPECIES_PIDGEY'
    if twirl or peek or spar or waddle or bound:
        species = 'SPECIES_' + (twirl or peek or spar or waddle or bound).upper()
    if batch:
        names = BANKS[bank]
        ids = ', '.join('SPECIES_' + name.upper() for name in names)
        species = 'sCornerRoster[gPilotCase - 1]'
    setup = journey.SETUP.replace('SPECIES_BLASTOISE', species)
    if batch:
        setup = f'extern volatile u32 gPilotCase;\nstatic const u16 sCornerRoster[] = {{{ids}}};\n' + setup
    with patch.object(journey, 'SETUP', setup):
        journey.instrument(build, steps, (map_id, 2, 7))
    main = build / 'src/main.c'
    code = journey.replace_once(main.read_text(), 'if (step->shot) gPilotShot = step->shot;', '')
    if greeting:
        code = journey.replace_once(code, 'if (++sCoastIdle < 30) return;', '''
        if (sCoastIndex == 4)
        {
            if (sCoastIdle == 25 || sCoastIdle == 65) gPilotKeys = DPAD_DOWN;
            if (sCoastIdle == 55) gPilotKeys = DPAD_UP;
            if (++sCoastIdle < 90) return;
        }
        else if (++sCoastIdle < 30) return;''')
    if idle or hover or bird or twirl or peek or spar or waddle or bound:
        code = journey.replace_once(code, 'if (++sCoastIdle < 30) return;',
            'if (++sCoastIdle < (sCoastIndex == 4 ? 175 : 30)) return;')
    main.write_text(code)
    anchor = '    sprite->invisible = FALSE;'
    probe = IDLE_PROBE if idle else GREETING_PROBE if greeting or hover or bird else PROBE
    if twirl or spar:
        probe = TWIRL_PROBE
    if peek or waddle:
        probe = PEEK_PROBE
    if bound:
        probe = bound_probe(5+dx, 7+dy, dx, dy)
        if glance:
            probe = probe.replace('i = gPilotResult[23]++;', 'i = gPilotResult[23]++ - 80;')
    if bank == 'regional-pack' and not baseline:
        probe = probe.replace('sample[0] = 1;', '''sample[0] = size == 512 && sprite->oam.size == SPRITE_SIZE(32x32)
            && tiles == gPartnerFrames[sprite->sIcon].frames[animationFrame] && animationFrame < 6;''')
    (build / 'src/party_follower.c').write_text(journey.replace_once(source.read_text(), anchor, anchor + probe))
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
    command = [str(runner), str(build / 'pokefirered.gba'), str(out / 'corner'), str(len(names)) if batch else '1',
               *['0x' + symbols[k] for k in ('gPilotCase', 'gPilotStage', 'gPilotResult', 'gPilotKeys', 'gPilotShot')]]
    if bank == 'regional-pack':
        from concurrent.futures import ThreadPoolExecutor
        def worker(first):
            return subprocess.check_output(command + [str(first), '4'], timeout=900, text=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            result = ''.join(pool.map(worker, range(1, min(4, len(names)) + 1)))
    else:
        result = subprocess.check_output(command, timeout=60, text=True)
    if batch:
        for case, name in enumerate(names, 1):
            folder = out / name
            folder.mkdir(exist_ok=True)
            for image in out.glob(f'corner-case{case}-step*.png'):
                image.replace(folder / image.name.replace(f'case{case}-', 'case1-'))
            row = bytes.fromhex(re.search(f'case={case} stage=3 text=([0-9a-f]+)', result)[1])
            assert row[:2] == bytes([5, 0]) and row[4:8] == bytes([5+dx, 7+dy, 0, 0]), row[:8]
            if bank == 'regional-pack':
                assert all(row[24+5*i] == 1 for i in range(16)), (name, row[:104])
                assert len(list(folder.glob('corner-case1-step*.png'))) >= 8, name
            else:
                check_corner(row, folder, name, baseline, False)
        return
    row = bytes.fromhex(re.search('case=1 stage=3 text=([0-9a-f]+)', result)[1])
    assert row[:2] == bytes([5, 0]) and row[4:8] == bytes([5+dx, 7+dy, 0, 0]), row[:8]
    if bound:
        return check_bound(row, out, bound, direction, baseline, glance)
    if waddle:
        assert row[23] >= 80
        samples = [(((v >> 4) + 8) % 16 - 8, (v >> 2) & 3, v & 3) for v in row[24:104]]
        (out / 'motion.json').write_text(json.dumps(samples))
        expected = [(0, 0, 1)] * 80
        if not baseline:
            for start, side, pose in [(32, 1, 3), (52, -1, 2)]:
                arc = [(1, 0), (2, 1), (2, 1)] + [(3, 0)] * 4 + [(2, 1), (2, 1), (1, 0)]
                expected[start:start + 20] = [(x * side, y, pose if i < 7 else 1)
                                             for i, (x, y) in enumerate(arc) for _ in range(2)]
        assert samples == expected, samples
        assert all((out / f'corner-case1-step{i}.png').stat().st_size for i in range(0, 80, 2))
        print('PASS', waddle, '80 waddle positions, heights and poses')
        return
    if peek:
        assert row[23] >= 80
        samples = [(v >> 4, (v >> 2) & 3, v & 3) for v in row[24:104]]
        (out / 'motion.json').write_text(json.dumps(samples))
        expected = [(0, 0, 1)] * 80
        if not baseline:
            rise = [(1, 1), (1, 2), (2, 2), (3, 2), (4, 2), (4, 1), (4, 1)]
            arc = rise + [(4, 0)] * 18 + rise[::-1]
            expected[32:64] = [(x, y, 3 if i < 20 else 2) for i, (x, y) in enumerate(arc)]
        assert samples == expected, samples
        assert all((out / f'corner-case1-step{i}.png').stat().st_size for i in range(0, 80, 2))
        print('PASS', peek, '80 sidestep positions, heights and poses')
        return
    if spar:
        assert row[23] >= 80
        samples = [(v & 15, v >> 4) for v in row[24:104]]
        (out / 'motion.json').write_text(json.dumps(samples))
        expected = [(1, 0)] * 80
        if not baseline:
            for start, pose in [(32, 10), (48, 2)]:
                expected[start:start+12] = [(pose, h) for h in [1, 2, 3, 3, 3, 3, 2, 1, 0, 0, 0, 0]]
        assert samples == expected, samples
        assert all((out / f'corner-case1-step{i}.png').stat().st_size for i in range(0, 80, 2))
        print('PASS', spar, '80 practice poses and heights')
        return
    if twirl:
        assert row[23] >= 80
        samples = [(v & 15, v >> 4) for v in row[24:104]]
        (out / 'motion.json').write_text(json.dumps(samples))
        expected = [(1, 0)] * 80
        if not baseline:
            poses = [10] * 8 + [0] * 8 + [2] * 8
            heights = [1, 2, 3, 3, 4, 4, 4, 4, 3, 3, 2, 1]
            expected[32:56] = [(pose, heights[i//2]) for i, pose in enumerate(poses)]
        assert samples == expected, samples
        assert all((out / f'corner-case1-step{i}.png').stat().st_size for i in range(0, 80, 2))
        print('PASS', twirl, '80 twirl poses and heights')
        return
    if bird:
        heights = [24 - v for v in row[24:104]]
        (out / 'motion.json').write_text(json.dumps(heights))
        assert row[23] >= 80
        expected = [0] * 80
        if not baseline:
            expected[24:35] = [1, 2, 3, 4, 5, 5, 5, 4, 3, 2, 1]
            expected[40:47] = [1, 2, 3, 3, 3, 2, 1]
        assert heights == expected, heights
        assert all((out / f'corner-case1-step{i}.png').stat().st_size for i in range(0, 80, 2))
        print('PASS Pidgey double hop', heights)
        return
    if hover:
        heights = [22 - v for v in row[24:104]]
        (out / 'motion.json').write_text(json.dumps(heights))
        assert row[23] >= 80
        if baseline:
            assert heights == [0] * 80
        else:
            assert min(heights) == 1 and max(heights) == 4
            assert heights[:16] == heights[64:]
            assert all(abs(a - b) <= 1 for a, b in zip(heights, heights[1:]))
        assert all((out / f'corner-case1-step{i}.png').stat().st_size for i in range(0, 80, 2))
        print('PASS Magnemite hover', heights)
        return
    if idle:
        poses = list(row[24:104])
        (out / 'motion.json').write_text(json.dumps(poses))
        assert row[23] >= 160
        expected = [1] * 80
        if not baseline:
            # Pikachu makes its short bound before the normal two glances.
            expected[16:23] = [10] * 7
            expected[27:34] = [2] * 7
            expected[48:58] = [10] * 10
            expected[64:74] = [2] * 10
        assert poses == expected, poses
        for i in (60, 106, 122, 138, 156):
            assert (out / f'corner-case1-step{i}.png').stat().st_size > 0
        print('PASS 80 idle poses')
        return
    if greeting:
        lifts = [(22 if icon else 24) - v for v in row[24:24 + min(row[23], 80)]]
        print(lifts)
        (out / 'motion.json').write_text(json.dumps(lifts))
        hop = [1, 2, 3, 4, 4, 4, 4, 3, 2, 1]
        assert len(lifts) >= 70
        expected = [0] * len(lifts)
        if not baseline:
            for start in (12, 52):
                expected[start:start + len(hop)] = hop
        assert lifts == expected
        assert (out / 'corner-case1-step18.png').stat().st_size > 0
        return
    check_corner(row, out, bank, baseline, icon)


def check_corner(row, out, bank, baseline, icon):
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
        if baseline and bank in WINGED_BUGS:
            assert samples[i] == [-i, 22 - i - int(i < 6 or i >= 10), int(i >= 8), 8], (i, samples[i])
            continue
        if baseline and bank in STARTERS + FAMILIES + ROUTE_FAMILIES + GARDEN + BUGS + SPIDERS + MOTHS + MUSHROOMS + SKATERS:
            assert samples[i] == [-i, 22 - i - int(9 <= i <= 14), int(0 < i <= 8), 8], (i, samples[i])
            continue
        if icon:
            rise = int(not baseline and 9 <= i <= 14)
            flip = 0 if baseline and i <= 4 else 8
            assert samples[i] == [-i, 22 - i - rise, int(0 < i <= 8), flip], (i, samples[i])
            continue
        rise = int(4 <= i <= 12) if baseline else int(2 <= i <= 14) + int(6 <= i <= 10)
        turn = 0 if baseline else 4
        if bank in FIRE or bank in HOPPERS or (bank is None and not baseline):
            rise = int(2 <= i <= 14) + int(6 <= i <= 10)
            turn = 4 if baseline else 6
            if not baseline:
                rise += int(3 <= i <= 9) + int(5 <= i <= 7)
        elif bank in GRASS or bank in POUNCERS:
            turn = 4 if baseline else 9
            rise = int(2 <= i <= 14) + int(6 <= i <= 10)
            if not baseline:
                rise += int(6 <= i <= 13) + int(8 <= i <= 11)
        elif bank in TWIRL:
            turn = 4 if baseline else 10
            rise = int(2 <= i <= 14) + int(6 <= i <= 10)
            if not baseline:
                rise += int(4 <= i <= 12) + int(6 <= i <= 10)
        elif bank in SPAR:
            turn = 4 if baseline else 8
            rise = int(2 <= i <= 14) + int(6 <= i <= 10)
            if not baseline:
                rise = int(10 <= i <= 13 or 2 <= i <= 6) + int(3 <= i <= 5)
        elif bank in WATER or bank in WADDLERS:
            turn = 4 if baseline else 8
            rise = int(2 <= i <= 14) + int(6 <= i <= 10) if baseline else int(2 <= i <= 6 or 10 <= i <= 14)
        elif bank == "charizard" or bank in GLIDE:
            turn = 4 if baseline else 8
            rise = (int(2 <= i <= 14) + int(6 <= i <= 10)) if baseline else int(4 <= i <= 12)
        elif bank in ('spearow', 'fearow'):
            rise = int(2 <= i <= 14) + int(6 <= i <= 10)
            if baseline:
                turn = 8
                rise += min(i // 2, (16-i) // 2, 3)
            elif bank == 'spearow':
                turn = 6
                rise += max(0, 2 - abs(i - 6) // 2)
            else:
                turn = 10
                rise += min(i // 2, (16-i) // 2, 2)
        elif bank:
            rise = int(2 <= i <= 14) + int(6 <= i <= 10)
            turn = 4 if baseline else 8
            if not baseline:
                rise += min(i // 2, (16-i) // 2, 3)
        facing = [1, 0] if i <= turn else [2, 8]
        x = -i
        if not baseline and bank in BIRDS:
            rise -= min(2 * (16 - i), 2 * i, 12)
            x -= max(0, min(16 - i, i - 5))
        assert samples[i] == [x, 24 - i - rise, *facing], (i, samples[i])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--source', type=Path, default=journey.GAME / 'src/party_follower.c')
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--icon', action='store_true', help='Check the two-frame Plusle icon')
    parser.add_argument('--greeting', action='store_true', help='Turn toward the follower twice')
    parser.add_argument('--idle', action='store_true', help='Check both directional glances at rest')
    parser.add_argument('--hover', action='store_true', help='Check a full Magnemite hover cycle')
    parser.add_argument('--bird', action='store_true', help='Check two Pidgey hops at rest')
    parser.add_argument('--twirl', choices=TWIRL)
    parser.add_argument('--peek', choices=POUNCERS)
    parser.add_argument('--spar', choices=SPAR)
    parser.add_argument('--waddle', choices=WADDLERS)
    parser.add_argument('--bound', choices=HOPPERS + GLIDE + BIRDS)
    parser.add_argument('--direction', choices=DIRECTIONS, default='north')
    parser.add_argument('--glance', action='store_true', help='Verify the second 80 frames of --bound')
    parser.add_argument('--bank', choices=BIRDS + HOPPERS + GLIDE + POUNCERS + WADDLERS + TWIRL + SPAR + STARTERS + list(BANKS), help='Check directional movement into a bend')
    args = parser.parse_args()
    if args.bank and any((args.bound, args.icon, args.idle, args.greeting, args.bird, args.hover,
                          args.twirl, args.peek, args.spar, args.waddle)):
        parser.error('--bank needs a separate run')
    if args.glance and not args.bound:
        parser.error('--glance requires --bound')
    if args.bound and any((args.icon, args.greeting, args.idle, args.hover, args.bird, args.twirl, args.peek, args.spar, args.waddle)):
        parser.error('--bound needs a separate run')
    if args.direction != 'north' and not args.bound:
        parser.error('Only --bound tests all four directions')
    if args.waddle and any((args.icon, args.greeting, args.idle, args.hover, args.bird, args.twirl, args.peek, args.spar)):
        parser.error('--waddle needs a separate run')
    if args.spar and (args.icon or args.greeting or args.idle or args.hover or args.bird or args.twirl or args.peek):
        parser.error('--spar needs a separate run')
    if args.idle and (args.icon or args.greeting):
        parser.error('--idle needs the directional Pikachu sheet and no greeting')
    if args.hover and (args.icon or args.greeting or args.idle):
        parser.error('--hover uses Magnemite without other probes')
    if args.bird and (args.icon or args.greeting or args.idle or args.hover):
        parser.error('--bird uses Pidgey without other probes')
    if args.twirl and (args.icon or args.greeting or args.idle or args.hover or args.bird):
        parser.error('--twirl needs a separate run')
    if args.peek and (args.icon or args.greeting or args.idle or args.hover or args.bird or args.twirl):
        parser.error('--peek needs a separate run')
    run(args.build.resolve(), args.source, args.out.resolve(), args.baseline, args.icon, args.greeting, args.idle, args.hover, args.bird, args.twirl, args.peek, args.spar, args.waddle, args.bound, args.direction, args.glance, args.bank)
