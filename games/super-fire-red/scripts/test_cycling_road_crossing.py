"""Cross Route 110 in both directions on foot and by bicycle, using only controls after setup."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_rustboro_interiors import Walk
from test_victory_road import run_paths

STREET = 'MAP_HOENN_ROUTE110'
NORTH = STREET+'_SEASIDE_CYCLING_ROAD_NORTH_ENTRANCE'
SOUTH = STREET+'_SEASIDE_CYCLING_ROAD_SOUTH_ENTRANCE'
COMMANDS = 'R3 U9 R6 D23 L15 D23 R5 D23 R11 D15 L9 U3'


def crossing(reverse):
    src,dst = (SOUTH,NORTH) if reverse else (NORTH,SOUTH)
    x,y = (16,89) if reverse else (15,17)
    tx,ty = (15,17) if reverse else (16,89)
    w = Walk(x,y,src,(1,5),STREET)
    w.go('U1 R11 D1')
    w.path.append(('DOWN',STREET,x+3,y))
    commands = COMMANDS
    if reverse:
        commands = ' '.join(reversed(commands.split())).translate(str.maketrans('UDLR','DURL'))
    w.go(commands)
    assert w.path[-1][1:] == (STREET,tx+3,ty)
    w.path.append(('UP',dst,12,5))
    w.go('U1 L11 D1')
    w.path.append(('DOWN',STREET,tx,ty))
    return w.path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable game copy with DEWFORD_ACTIVE unset')
    out = build/'crossing'
    out.mkdir(exist_ok=True)
    paths = [crossing(False),crossing(True)]
    # Both routes have 15 steps into the road and 15 steps out. Mount via
    # the real registered-item shortcut after leaving the first gatehouse.
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(driver.HOOK,anchor,"""
    if (gPilotCase >= 3 && arrived && field)
    {
        u16 n = sCoastIndex - sStops[gPilotCase-1];
        bool8 riding = TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_MACH_BIKE | PLAYER_AVATAR_FLAG_ACRO_BIKE);
        if (n == 15 && !riding)
        {
            if (++sCoastIdle == 25) gPilotKeys = SELECT_BUTTON;
            return;
        }
        if (n > 15 && sCoastIndex < sStops[gPilotCase]-15 && !riding)
            gPilotResult[7] = 5;
    }
""" + anchor)
    setup = '#include "item.h"\n' + driver.replace_once(driver.SETUP,'    WarpIntoMap();',"""
    WarpIntoMap();
    if (gPilotCase >= 3)
    {
        AddBagItem(ITEM_BICYCLE, 1);
        FlagSet(FLAG_GOT_BICYCLE);
        gSaveBlock1Ptr->registeredItem = ITEM_BICYCLE;
    }""")
    paths *= 2
    with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
        run_paths(build,out,paths)
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
