"""Walk the signal quest from the port to both cabins, the captain and back."""
import argparse
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_aqua_signal import CABIN, CAPTAIN, MIRROR, PORT
from test_goldenrod_store import walk
from test_victory_road import run_paths


def mission():
    deck = 'MAP_JOHTO_SS_AQUA_EXTERIOR'
    main = 'MAP_JOHTO_SS_AQUA_1F_CORRIDOR'
    upper = 'MAP_JOHTO_SS_AQUA_2F_CORRIDOR'
    route = [PORT]
    talks = []

    def talk(at, key='UP'):
        assert route[-1][-3:] == at
        talks.append(len(route))
        route.append((key, *at))

    talk(PORT)
    walk(route, 'RRUU')
    route.append(('UP', deck, 32, 5))
    walk(route, 'D' * 9)
    route.append(('DOWN', main, 19, 2))
    walk(route, 'D' * 7 + 'L' * 14 + 'D')
    route.append(('DOWN', CABIN[0], 2, 2))
    walk(route, 'DD')
    talk(CABIN, 'DOWN')
    walk(route, 'UU')
    route.append(('UP', main, 5, 10))
    walk(route, 'UUL')
    route.append(('LEFT', upper, 2, 2))
    walk(route, 'DDRR' + 'D' * 7 + 'R' * 18)
    route.append(('UP', MIRROR[0], 4, 7))
    walk(route, 'UUURU')
    talk(MIRROR)
    walk(route, 'DLDDD')
    route.append(('DOWN', upper, 22, 11))
    walk(route, 'R' * 8 + 'U' * 9)
    route.append(('RIGHT', CAPTAIN[0], 3, 7))
    walk(route, 'UURR')
    talk(CAPTAIN)
    walk(route, 'LLDD')
    route.append(('LEFT', upper, 30, 2))
    walk(route, 'D' * 9 + 'L' * 26 + 'U' * 7 + 'LLUU')
    route.append(('RIGHT', main, 3, 8))
    walk(route, 'R' * 16 + 'U' * 6)
    route.append(('UP', deck, 32, 14))
    walk(route, 'U' * 9)
    route.append(('UP', PORT[0], 7, 2))
    walk(route, 'DDLL')
    talk(PORT)
    return route, talks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    route, talks = mission()
    out = build/'aqua-walk'
    out.mkdir(exist_ok=True)
    anchor = '    if (arrived && field && surf == step->surfing)'
    code = """
    {
        static const u16 talks[] = {TALKS};
        u8 i;
        for (i = 0; i < ARRAY_COUNT(talks); i++)
        {
            if (sCoastIndex != talks[i] || sCoastFrames > 920) continue;
            if (sCoastFrames == 1) gPilotKeys = step->keys;
            if (sCoastFrames == 25 || sCoastFrames == 225) gPilotKeys = A_BUTTON;
            if (sCoastFrames == 200) gPilotShot = 40 + i;
            if (!field && sCoastFrames >= 435 && sCoastFrames % 15 == 0)
                gPilotKeys = B_BUTTON;
            if (sCoastFrames == 920 && (VarGet(VAR_0x40CB) != i+1 ||
                BagGetQuantityByItemId(ITEM_BIG_PEARL) != (i == 4)))
                gPilotResult[7] = 8 + i;
            return;
        }
    }
""".replace('TALKS', ','.join(str(n) for n in talks))
    hook = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n'
    hook += driver.replace_once(driver.HOOK, anchor, code + anchor)
    setup = '#include "game_settings.h"\n' + driver.SETUP.rstrip().removesuffix('}') + """
    VarSet(VAR_0x40F8, 3);
    VarSet(VAR_0x40CB, 0);
    gSaveBlock2Ptr->optionsTextSpeed = 2;
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
}
"""
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [route], checkpoints=True, timeout=300)
    print(len(route)-1, 'commands including five conversations')


if __name__ == '__main__':
    main()

