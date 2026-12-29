"""Capture Merrp idle cycles in a disposable, prebuilt GBA checkout."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_follower_corner as corner


SPECIES = ['rayquaza', 'groudon', 'kyogre', 'magikarp', 'magnemite', 'ponyta']
PROBE = """
    if (!remaining && sprite->sLeaderX == MAP_OFFSET + 5 && sprite->sLeaderY == MAP_OFFSET + 6)
    {
        extern u8 gPilotResult[];
        extern volatile u32 gPilotShot;
        u8 i = gPilotResult[23]++;
        if (i < 80)
        {
            // 2 and 3 are the two north-facing poses of a Merrp sheet.
            gPilotResult[24 + i] = tiles == gPartnerFrames[sprite->sIcon].frames[animationFrame]
                ? animationFrame : 255;
            if (i % 4 == 0)
                gPilotShot = i + 1;
        }
    }
"""


def check_idle(row, folder, species, baseline, _):
    samples = row[24:104]
    assert row[23] >= 80 and len(samples) == 80, (species, row[23])
    assert set(samples) == ({2} if baseline else {2, 3}), (species, list(samples))
    for frame in range(0, 80, 4):
        assert (folder / f'corner-case1-step{frame}.png').stat().st_size > 0
    (folder / 'poses.txt').write_text(''.join(map(str, samples)))
    print('PASS', species, '80 samples and 20 captures')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--source', type=Path, default=corner.journey.GAME / 'src/party_follower.c')
    args = parser.parse_args()
    driver = corner.journey
    hook = driver.replace_once(driver.HOOK, 'if (++sCoastIdle < 30) return;',
                               'if (++sCoastIdle < (sCoastIndex == 4 ? 140 : 30)) return;')
    with patch.dict(corner.BANKS, {'idle': SPECIES}), patch.object(corner, 'PROBE', PROBE), \
            patch.object(driver, 'HOOK', hook), patch.object(corner, 'check_corner', check_idle):
        corner.run(args.build.resolve(), args.source, args.out.resolve(), args.baseline, bank='idle')


if __name__ == '__main__':
    main()
