"""Test the Route 134 dive, both rooms and the return to Surf."""
from unittest.mock import patch
import test_sootopolis_dive as dive


def sealed(_):
    route = 'MAP_HOENN_ROUTE134'
    seabed = 'MAP_HOENN_UNDERWATER_ROUTE134'
    underwater = 'MAP_HOENN_UNDERWATER_SEALED_CHAMBER'
    cave = 'MAP_HOENN_SEALED_CHAMBER_OUTER_ROOM'
    end = 'MAP_HOENN_SEALED_CHAMBER_INNER_ROOM'
    steps = [
        ('A', 'MAP', seabed, 60, 31, 0),
        ('UP', 'MAP', underwater, 10, 14, 0),
        ('UP', 'POS', underwater, 10, 13, 0),
        ('B', 'MAP', cave, 10, 13, 1),
        *(('UP', 'POS', cave, 10, y, int(y >= 6)) for y in range(12, 2, -1)),
        ('UP', 'MAP', end, 10, 14, 0),
        ('DOWN', 'MAP', cave, 10, 3, 0),
        *(('DOWN', 'POS', cave, 10, y, int(y >= 6)) for y in range(4, 14)),
        ('A', 'MAP', underwater, 10, 13, 0),
        ('DOWN', 'POS', underwater, 10, 14, 0),
        ('DOWN', 'MAP', seabed, 60, 31, 0),
        ('B', 'MAP', route, 60, 31, 1),
    ]
    return (route, 60, 31), steps


if __name__ == '__main__':
    with patch.object(dive, 'journey', sealed):
        dive.main()
