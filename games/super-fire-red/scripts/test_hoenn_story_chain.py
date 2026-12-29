"""Check Hoenn's numbered progression against attached map events, not just labels.

This is a control-flow overapproximation. Unknown choices, flags and battle outcomes
can go either way. The emulator fixtures cover the concrete paths separately.
"""
import json
import operator
from pathlib import Path
import re
import unittest

MAPS = Path(__file__).resolve().parents[1] / 'data/maps'
SHIP = 'Hoenn_SlateportCity_SternsShipyard_2F'
BAG = ('Hoenn_Route101', 'Hoenn_Route101_EventScript_Object2')
NAVIGATOR = (SHIP, SHIP + '_Navigator')
TRANSITIONS = [
    ('Hoenn_Route101', 'Hoenn_Route101_EventScript_StartRescue'),
    BAG, BAG,
    ('Hoenn_LittlerootTown_MaysHouse_2F', 'Hoenn_LittlerootTown_MaysHouse_2F_EventScript_Object0'),
    ('Hoenn_RustboroCity_DevonCorp_1F', 'Hoenn_RustboroCity_DevonCorp_1F_Reception'),
    ('Hoenn_SlateportCity_SternsShipyard_1F', 'Hoenn_SlateportCity_SternsShipyard_1F_Engineer'),
    NAVIGATOR,
    (SHIP, 'Hoenn_Scouts_Aqua'),
    (SHIP, 'Hoenn_Scouts_Magma'),
    ('Hoenn_MtChimney', 'Chimney_Researcher'),
    ('Hoenn_SeafloorCavern_Room9', 'Seafloor_Engineer'),
    ('Hoenn_MagmaHideout_1F', 'Magma_Log'),
    ('Hoenn_AquaHideout_1F', 'Aqua_Log'),
    ('Hoenn_MagmaHideout_4F', 'Magma_Valve'),
    ('Hoenn_AquaHideout_B2F', 'Aqua_Dock'),
    ('Hoenn_MossdeepCity_SpaceCenter_2F', 'SkyRelay_Scientist'),
    NAVIGATOR,
    ('Hoenn_EverGrandeCity_HallOfFame', 'LeagueBook_Inspect'),
    ('Johto_GoldenrodCity_RadioTower_5F', 'JohtoRelay_Host'),
]


def first_writes(lines, entry, current):
    """Resolve local jumps and track the first story update on each branch."""
    labels = {line.rstrip(':'): i for i, line in enumerate(lines) if line.endswith(':')}
    stack, seen, values = [labels[entry]], set(), set()
    while stack:
        i = stack.pop()
        if i in seen or i >= len(lines):
            continue
        seen.add(i)
        ins = lines[i]
        if ins.startswith('setvar VAR_HOENN_STORY,'):
            values.add(int(ins.split(',')[1]))
            continue
        if ins in ('end', 'return'):
            continue
        if ins.startswith(('goto', 'trainerbattle_double ')):
            target = ins.split()[-1]
            compare = re.fullmatch(r'goto_if_(\w+) VAR_HOENN_STORY, (\d+), \w+', ins)
            if compare:
                condition, value = compare.groups()
                stack.append(labels[target] if getattr(operator, condition)(current, int(value)) else i + 1)
                continue
            if target in labels:
                stack.append(labels[target])
            if ins.startswith('goto '):
                continue
        stack.append(i + 1)
    return values


class HoennStory(unittest.TestCase):
    def test_stages(self):
        for stage, (area, entry) in enumerate(TRANSITIONS):
            with self.subTest(stage=stage, area=area):
                data = json.loads((MAPS/area/'map.json').read_text(encoding='utf8'))
                triggers = [event for group in ('coord_events', 'object_events', 'bg_events')
                            for event in data[group] if event.get('script') == entry]
                self.assertTrue(triggers)
                if stage == 0:
                    self.assertTrue(any(e['var'] == 'VAR_HOENN_STORY' and int(e['var_value']) == 0
                                        for e in triggers))
                lines = [line.split('@')[0].strip() for line in
                         (MAPS/area/'scripts.inc').read_text(encoding='utf8').splitlines()]
                self.assertEqual(first_writes(lines, entry, stage), {stage + 1})
                if stage != 0:  # The opening scene is a coordinate event, gated in map.json.
                    for later in range(stage + 1, 20):
                        self.assertTrue(all(x >= later for x in first_writes(lines, entry, later)), later)

    def test_only_expected_writers(self):
        writes = []
        for path in MAPS.glob('*/scripts.inc'):
            source = path.read_text(encoding='utf8')
            for value in re.findall(r'^\s*setvar VAR_HOENN_STORY, (\d+)', source, flags=re.M):
                writes.append((int(value), path.parent.name))
        self.assertEqual(sorted(writes), [(i, area) for i, (area, _) in enumerate(TRANSITIONS, 1)])


if __name__ == '__main__':
    unittest.main()
