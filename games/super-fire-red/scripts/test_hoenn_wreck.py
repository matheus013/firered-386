"""Check the Route 108 wreck branches, including the submerged passage."""
from pathlib import Path
import argparse
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths

SHIP = 'MAP_HOENN_ABANDONED_SHIP_'
DECK = SHIP + 'DECK'
F1 = SHIP + 'CORRIDORS_1F'
B1 = SHIP + 'CORRIDORS_B1F'
HIDDEN = SHIP + 'HIDDEN_FLOOR_CORRIDORS'
FLOOD = SHIP + 'ROOM_B1F'
U1 = SHIP + 'UNDERWATER1'
U2 = SHIP + 'UNDERWATER2'
ROUTE = 'MAP_HOENN_ROUTE108'


def routes():
    cases = [
        [(ROUTE, 29, 6), ('UP', DECK, 16, 8), ('RIGHT', ROUTE, 29, 6)],
        [(DECK, 9, 8), ('UP', SHIP + 'CAPTAINS_OFFICE', 3, 7), ('LEFT', DECK, 9, 8)],
        [(DECK, 13, 8), ('UP', F1, 19, 3), ('RIGHT', DECK, 13, 8)],
        [(F1, 2, 3), ('UP', B1, 19, 3), ('RIGHT', F1, 2, 3)],
        [(B1, 10, 3), ('UP', FLOOD, 6, 2), ('UP', B1, 10, 3)],
    ]
    for hall, x, cabin in [(F1, 6, 'ROOMS_1F'), (F1, 14, 'ROOMS2_1F'),
                           (B1, 2, 'ROOMS_B1F'), (B1, 18, 'ROOMS2_B1F'),
                           (HIDDEN, 6, 'HIDDEN_FLOOR_ROOMS')]:
        cases.append([(hall, x, 3 if hall != HIDDEN else 2),
                      ('UP', SHIP + cabin, 2, 2), ('UP', hall, x, 3 if hall != HIDDEN else 2)])
    cases.append([(FLOOD, 6, 4), ('DOWN', FLOOD, 6, 5, 1), ('A', U1, 6, 5),
                  *(('DOWN', U1, 6, y) for y in range(6, 9)),
                  ('DOWN', U2, 6, 8), ('UP', U2, 6, 7), ('B', HIDDEN, 6, 7, 1),
                  ('A', U2, 6, 7), ('DOWN', U2, 6, 8), ('DOWN', U1, 6, 8),
                  ('UP', U1, 6, 7), ('B', FLOOD, 6, 7, 1),
                  ('UP', FLOOD, 6, 6, 1), ('UP', FLOOD, 6, 5, 1), ('UP', FLOOD, 6, 4)])
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build / 'wreck'
    out.mkdir(exist_ok=True)
    hook = '#define DPAD_A A_BUTTON\n#define DPAD_B B_BUTTON\n' + driver.HOOK
    hook = driver.replace_once(hook, 'if (step->surfing && !surf)', """
    if (step->keys == A_BUTTON || step->keys == B_BUTTON)
        gPilotKeys = field && sCoastFrames % 30 == 1 ? step->keys : 0;
    else if (step->surfing && !surf)""")
    with patch.object(driver, 'HOOK', hook):
        run_paths(build, out, routes())
