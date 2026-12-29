"""Walk up to each expansion coach in mGBA, open the editor, cancel and move."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

INTERACT = """
    if (sCoastIndex == sStops[gPilotCase-1] + 2 && gPilotResult[8] < 30)
    {
        extern bool8 CoachScreenActive(void);
        gPilotKeys = 0;
        if (CoachScreenActive())
        {
            if (++gPilotResult[8] == 20) gPilotShot = 21;
            if (gPilotResult[8] == 30) gPilotKeys = B_BUTTON;
        }
        else if (++sCoastFrames > 900)
        {
            gPilotResult[7] = 2;
            gPilotShot = 100;
            gPilotStage = 3;
        }
        else if (sCoastFrames % 24 == 1) gPilotKeys = A_BUTTON;
        return;
    }
"""
PROBE = """
bool8 CoachScreenActive(void)
{
    return gMain.callback2 == CB2_Training && gMain.state == 1;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled game copy with DEWFORD_ACTIVE unset')
    out = build/'coaches'
    out.mkdir(exist_ok=True)
    paths = []
    for region, count in [('Hoenn', 15), ('Johto', 12)]:
        maps = sorted((driver.GAME/'data/maps').glob(region+'_*_PokemonCenter_1F/map.json'))
        assert len(maps) == count
        for p in maps:
            area = json.loads(p.read_bytes())['id']
            paths.append([(area,10,8), ('UP',area,10,7), ('LEFT',area,9,7)])
    lobby = 'MAP_JOHTO_ECRUTEAK_CITY_BATTLE_TOWER_LOBBY'
    paths.append([(lobby,6,7), ('UP',lobby,6,6), ('DOWN',lobby,6,7)])
    if args.baseline:
        run_paths(build,out,[paths[0],paths[15]],True)
        return
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = driver.replace_once(driver.HOOK,anchor,INTERACT+anchor)
    screen = build/'src/training_screen.c'
    original = screen.read_bytes()
    try:
        screen.write_bytes(original + PROBE.encode())
        with patch.object(driver, 'HOOK', hook):
            run_paths(build,out,paths)
    finally:
        screen.write_bytes(original)


if __name__ == '__main__':
    main()
