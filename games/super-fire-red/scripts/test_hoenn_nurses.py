"""Verify the eastern Hoenn or Johto route nurses, HP/PP and respawn on a disposable build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths


def path_for(city, x, y, prefix='MAP_HOENN_'):
    outside = (prefix + city, x, y)
    center = outside[0] + '_POKEMON_CENTER_1F'
    return [outside,
            *(('UP', center, 7, row) for row in range(8, 3, -1)),
            ('UP', center, 7, 4),  # Stop at the counter and interact before leaving.
            *(('DOWN', center, 7, row) for row in range(5, 9)),
            ('DOWN', *outside)]


INJURY = """
    {
        u16 hp = 1;
        u8 pp = 0;
        SetMonData(&gPlayerParty[0], MON_DATA_HP, &hp);
        SetMonData(&gPlayerParty[0], MON_DATA_PP1, &pp);
    }
"""

NURSE = """
    if (step->shot == 7 && arrived)
    {
        struct Pokemon *mon = &gPlayerParty[0];
        u16 hp = GetMonData(mon, MON_DATA_HP);
        u16 maxHp = GetMonData(mon, MON_DATA_MAX_HP);
        u8 pp = GetMonData(mon, MON_DATA_PP1);
        if (sCoastFrames == 1 && hp == 1 && pp == 0)
            gPilotResult[8] = 1;
        if (sCoastFrames == 100)
            gPilotShot = 13;
        if (sCoastFrames == 455)
            gPilotShot = 14;
        if (hp != maxHp || pp == 0 || !field)
        {
            if ((sCoastFrames % 8) < 3)
                gPilotKeys = hp == maxHp ? B_BUTTON : A_BUTTON;
            return;
        }
        gPilotResult[9] = hp > 1;
        gPilotResult[10] = pp;
    }
    if (step->shot == 12 && arrived && field)
    {
        const struct WarpData *warp = &gSaveBlock1Ptr->lastHealLocation;
        gPilotResult[11] = warp->mapGroup == group && warp->mapNum == map
            && warp->x == x && warp->y == y;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--johto', action='store_true', help='Check Safari Gate and Mt Silver')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').is_file() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('johto-nurses' if args.johto else 'nurses')
    out.mkdir(exist_ok=True)
    if args.johto:
        paths = [path_for('SAFARI_ZONE_GATE', 11, 16, 'MAP_JOHTO_'),
                 path_for('MT_SILVER_OUTSIDE', 25, 15, 'MAP_JOHTO_')]
    else:
        paths = [path_for('MOSSDEEP_CITY', 28, 17),
                 path_for('SOOTOPOLIS_CITY', 43, 32),
                 path_for('PACIFIDLOG_TOWN', 8, 16),
                 path_for('EVER_GRANDE_CITY', 27, 49)]
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK, anchor, NURSE + anchor)
    flag = '    FlagSet(FLAG_BADGE05_GET);'
    setup = driver.replace_once(driver.SETUP, flag, INJURY + flag)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, paths)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    for number, data in records:
        row = bytes.fromhex(data)
        if list(row[8:12]) != [1, 1, 15, 1]:
            raise RuntimeError((number, 'initial injury, full HP, Surf PP, respawn', list(row[8:12])))
    print(f'PASS {len(paths)} nurses, HP, Surf PP and last heal coordinates')


if __name__ == '__main__':
    main()
