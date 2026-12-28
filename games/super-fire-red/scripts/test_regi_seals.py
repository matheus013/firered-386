"""Exercise all seals with real turns, walking, a wrong touch and a declined encounter."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths


# Each test starts south of the stone and tries a wrong face after a partial solution.
SITES = [('DESERT_RUINS', 'SEEEWW', [0,1,0,1,9,9]),
         ('ISLAND_CAVE', 'SNNNESWW', [0,1,0,1,2,3,9,9]),
         ('ANCIENT_TOMB', 'SESSNN', [1,0,1,2,9,9])]
RING = [(8,6), (9,6), (9,7), (9,8), (8,8), (7,8), (7,7), (7,6)]


def walk(area, sequence, states):
    room = 'MAP_HOENN_' + area
    pos = 4
    path = [(room, *RING[pos])]
    checks = [0]
    for face, state in zip(sequence, states, strict=True):
        target = 'NESW'.index(face)*2
        while pos != target:
            x, y = RING[pos]
            pos = (pos+1) % 8
            tx, ty = RING[pos]
            direction = {(0,1): 'DOWN', (0,-1): 'UP', (1,0): 'RIGHT', (-1,0): 'LEFT'}[tx-x,ty-y]
            path.append((direction,room,tx,ty))
            checks.append(0)
        path.append((['DOWN','LEFT','UP','RIGHT'][target//2],room,*RING[pos]))
        checks.append(1+state)
    return path, checks


INPUT = """
    {
        static const u8 checks[] = {STATES};
        static const u16 vars[] = {VAR_0x4034, VAR_0x403F, VAR_0x4041};
        if (checks[sCoastIndex])
        {
            if (sCoastFrames == 2) gPilotKeys = step->keys;
            if (sCoastFrames == 30) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 180)
            {
                if (field) gPilotResult[7] = 8;
                gPilotShot = 100 + ++gPilotResult[17];
            }
            if (sCoastFrames >= 200 && sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
            if (sCoastFrames < 290) return;
            if (VarGet(vars[gPilotCase-1]) + 1 != checks[sCoastIndex]) gPilotResult[7] = 9;
        }
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / ('seals-pt' if args.ptbr else 'seals')
    out.mkdir(exist_ok=True)
    paths, checks = zip(*(walk(*site) for site in SITES))
    hook = '#include "event_data.h"\n' + driver.HOOK
    anchor = '    if (arrived && field && surf == step->surfing)'
    code = INPUT.replace('STATES', ','.join(str(i) for row in checks for i in row))
    hook = driver.replace_once(hook, anchor, code + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP
    config = '    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;\n'
    if args.ptbr:
        config += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    setup = setup.rstrip().removesuffix('}') + config + '}\n'
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)


if __name__ == '__main__':
    main()
