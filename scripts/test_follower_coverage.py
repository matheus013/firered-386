"""Check motion routing, not the visual quality of each in-game frame."""
from pathlib import Path
import re
import unittest

GAME = Path(__file__).resolve().parents[1] / 'games/super-fire-red'


class Followers(unittest.TestCase):
    def test_every_species_has_one_motion_source(self):
        constants = (GAME/'include/constants/species.h').read_text(encoding='utf-8')
        ids = {key: int(value) for key, value in re.findall(
            r'^#define SPECIES_(\w+)\s+(\d+)', constants, re.M)}
        roster = {key for key, number in ids.items()
                  if 0 < number < ids['EGG'] and not key.startswith('OLD_UNOWN')}
        self.assertEqual(len(roster), 386)
        source = (GAME/'src/party_follower.c').read_text(encoding='utf-8')
        assigned = re.findall(r'\[SPECIES_(\w+)\]\s*=\s*(?:MOTION_|FLIGHT_|OBJ_EVENT_GFX_)', source)
        starters = (GAME/'src/data/follower_starters.h').read_text(encoding='utf-8')
        starters += (GAME/'src/data/follower_families.h').read_text(encoding='utf-8')
        starters += (GAME/'src/data/follower_routes.h').read_text(encoding='utf-8')
        starters += (GAME/'src/data/follower_garden.h').read_text(encoding='utf-8')
        starters += (GAME/'src/data/follower_bugs.h').read_text(encoding='utf-8')
        custom = re.findall(r'\[SPECIES_(\w+) - SPECIES_\w+\] = \{.paletteTag = TAG_NONE, .images = s(\w+)FollowerImages', starters)
        ranges = [('BULBASAUR', 'BLASTOISE'), ('CHIKORITA', 'FERALIGATR'), ('TREECKO', 'SWAMPERT')]
        expected = {name for name in roster if any(ids[first] <= ids[name] <= ids[last] for first, last in ranges)}
        expected.update('TOGEPI TOGETIC PICHU RAICHU CLEFFA CLEFABLE IGGLYBUFF EEVEE VAPOREON JOLTEON FLAREON ESPEON UMBREON'.split())
        expected.update('RATTATA RATICATE PIDGEOTTO SENTRET FURRET POOCHYENA MIGHTYENA ZIGZAGOON LINOONE SANDSHREW SANDSLASH PERSIAN'.split())
        expected.update('ODDISH GLOOM VILEPLUME BELLOSSOM BELLSPROUT WEEPINBELL VICTREEBEL HOPPIP SKIPLOOM JUMPLUFF SUNKERN SUNFLORA LOTAD LOMBRE LUDICOLO SEEDOT NUZLEAF SHIFTRY CACNEA CACTURNE'.split())
        expected.update('CATERPIE METAPOD BUTTERFREE WEEDLE KAKUNA BEEDRILL WURMPLE SILCOON BEAUTIFLY CASCOON DUSTOX LEDYBA LEDIAN SPINARAK ARIADOS VENONAT VENOMOTH PARAS PARASECT SURSKIT MASQUERAIN'.split())
        self.assertEqual(len(expected), 93)
        self.assertCountEqual([name for name, _ in custom], expected)
        for name, asset in custom:
            self.assertEqual(name, asset.upper())
            tiles = starters.split(f's{asset}FollowerTiles[3][32] = {{', 1)[1].split('};', 1)[0]
            words = re.findall(r'0x[0-9a-f]{8}', tiles)
            self.assertEqual(len(words), 96)
            self.assertEqual(len({tuple(words[i:i+32]) for i in (0, 32, 64)}), 3)
            assigned.append(name)
        families = re.findall(r'species >= SPECIES_(\w+) && species <= SPECIES_(\w+)', source)
        for first, last in families:
            assigned.extend(name for name in roster if ids[first] <= ids[name] <= ids[last]
                            and name not in {key for key, _ in custom})
        self.assertCountEqual(assigned, roster)


if __name__ == '__main__':
    unittest.main()
