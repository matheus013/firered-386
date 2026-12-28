"""Recreate a pre-expansion Mahogany Mart save and enter the basement after reset."""
from test_johto_island_save import run_save_test
from test_blackthorn_save import SAVE
from test_rocket_radio import ROUTES, SHOP, plan

# Simulate the old floor and its cached viewport. Leave all other save data intact.
LEGACY = """
            if (gPilotCase == 1)
            {
                int x, y;
                extern const struct MapLayout Mart_Layout;
                SetCurrentMapLayout(LAYOUT_MART);
                for (y = 5; y <= 6; y++)
                    for (x = 1; x <= 3; x++)
                        MapGridSetMetatileEntryAt(x + MAP_OFFSET, y + MAP_OFFSET,
                                                  Mart_Layout.map[y * 11 + x]);
            }
"""


def visits():
    start, legs = ROUTES['hideout']
    commands = plan(start, [legs[0], (*legs[1][:4], 'L1')])
    path = [start] + [(key, area, x, y, surf) for key, _, area, x, y, surf in commands]
    checkpoint = (SHOP, 4, 5, 0)
    assert path[3][1:] == checkpoint
    for _ in ('legacy', 'current'):
        yield path[:4]
        yield [checkpoint, *path[4:]]


if __name__ == '__main__':
    run_save_test(__doc__, 'mahogany-save', visits(), LEGACY + SAVE)
