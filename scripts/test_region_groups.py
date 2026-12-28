"""Regression tests for append-only region map allocation."""
import unittest
from .region_groups import register_map, group_family, JOHTO, JOHTO_ROOMS
from .hoenn_doors import preserve_interior_warps


class RegionGroups(unittest.TestCase):
    def test_existing_map_keeps_its_slot_after_split(self):
        groups = {'group_order': [JOHTO], JOHTO: ['old']}
        self.assertEqual(register_map(groups, JOHTO_ROOMS, 'old'), (0, 0))
        self.assertEqual(register_map(groups, JOHTO_ROOMS, 'first'), (1, 0))
        self.assertEqual(list(group_family(groups, JOHTO)), [JOHTO])

    def test_three_groups_at_signed_boundary(self):
        groups = {'group_order': []}
        for i in range(257):
            self.assertEqual(register_map(groups, JOHTO_ROOMS, str(i)), divmod(i, 128))
        self.assertEqual(register_map(groups, JOHTO_ROOMS, '128'), (1, 0))
        self.assertEqual([len(groups[k]) for k in group_family(groups, JOHTO_ROOMS)], [128,128,1])

    def test_group_overflow_is_atomic(self):
        order = [str(i) for i in range(128)]
        groups = {'group_order': order, **{k:[] for k in order}}
        with self.assertRaises(ValueError):
            register_map(groups, JOHTO_ROOMS, 'new')
        self.assertEqual(len(order),128)
        self.assertNotIn(JOHTO_ROOMS,groups)

    def test_preserve_door_to_overflow_group(self):
        base = 'gMapGroup_HoennInteriors'
        groups = {'group_order':[base],base:[f'Hoenn_House{i}' for i in range(128)]}
        register_map(groups, base, 'Hoenn_NewRoom')
        event = {'dest_map':'MAP_HOENN_NEW_ROOM'}
        exits, closed = [], ['MAP_NEW_ROOM']
        preserve_interior_warps({'warp_events':[event]}, groups, exits, closed)
        self.assertEqual(exits,[event])
        self.assertEqual(closed,[])
