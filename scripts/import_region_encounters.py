"""Import the wild encounter tables of the region pilot maps into hack-data/region_pilot_encounters.json.

balance_encounters.py appends these rows after the 386-species distribution, so Kanto and Sevii slots
stay untouched. Labels end in _Pilot (neither FireRed nor LeafGreen): the build compiles them in both
versions, and the player guides, audits and planner, which only read *_FireRed rows, leave them out
while the pilot maps are not reachable in normal play.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLOTS = {'land_mons': 12, 'water_mons': 5, 'rock_smash_mons': 5, 'fishing_mons': 10}  # FireRed field sizes
# (source repo, pinned commit, source label, source map, FireRed map, FireRed label, fields, reason)
TABLES = [
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute101', 'MAP_ROUTE101',
     'MAP_HOENN_ROUTE101', 'gHoennRoute101_Pilot', ['land_mons'], 'Emerald table unchanged'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute29', 'MAP_ROUTE29',
     'MAP_JOHTO_ROUTE29', 'gJohtoRoute29_Pilot', ['land_mons'],
     'day table (FireRed has no day/night); Rock Smash left out: its rocks are object events, not imported'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gNewBarkTown', 'MAP_NEW_BARK_TOWN',
     'MAP_JOHTO_NEW_BARK_TOWN', 'gJohtoNewBarkTown_Pilot', ['water_mons', 'fishing_mons'],
     'day table; HNS has 12 water slots, all Tentacool 25-29, FireRed has 5; empty land table and Rock Smash left out'),
    # Hoenn batch 1 (scripts/install_hoenn_batch1.py)
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute102', 'MAP_ROUTE102',
     'MAP_HOENN_ROUTE102', 'gHoennRoute102_Pilot', ['land_mons', 'fishing_mons'], 'Emerald tables unchanged; water left out (slot layout differs)'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute103', 'MAP_ROUTE103',
     'MAP_HOENN_ROUTE103', 'gHoennRoute103_Pilot', ['land_mons', 'fishing_mons'], 'Emerald tables unchanged; water left out (slot layout differs)'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gPetalburgCity', 'MAP_PETALBURG_CITY',
     'MAP_HOENN_PETALBURG_CITY', 'gHoennPetalburgCity_Pilot', ['fishing_mons'], 'Emerald fishing table; water left out (slot layout differs)'),
    # Johto batch 1 (scripts/install_johto_batch1.py); day tables, FireRed has no day/night
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute30', 'MAP_ROUTE30',
     'MAP_JOHTO_ROUTE30', 'gJohtoRoute30_Pilot', ['land_mons', 'water_mons'],
     'day table; fishing left out (HNS has 12 fishing slots, FireRed 10); Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute31', 'MAP_ROUTE31',
     'MAP_JOHTO_ROUTE31', 'gJohtoRoute31_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gCherrygroveCity', 'MAP_CHERRYGROVE_CITY',
     'MAP_JOHTO_CHERRYGROVE_CITY', 'gJohtoCherrygroveCity_Pilot', ['fishing_mons'],
     'day table; water left out (12 HNS slots with Tentacruel in 4, FireRed has 5); Rock Smash left out'),
    # Johto batch 2
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gVioletCity', 'MAP_VIOLET_CITY',
     'MAP_JOHTO_VIOLET_CITY', 'gJohtoVioletCity_Pilot', ['fishing_mons'],
     'day table; empty land table; water left out (12 HNS slots, FireRed has 5); Rock Smash left out'),
    # Johto batch 3
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute32', 'MAP_ROUTE32',
     'MAP_JOHTO_ROUTE32', 'gJohtoRoute32_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    # Johto batch 4 (Azalea Town only has Rock Smash in HNS: left out)
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute33', 'MAP_ROUTE33',
     'MAP_JOHTO_ROUTE33', 'gJohtoRoute33_Pilot', ['land_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gUnionCave_1F', 'MAP_UNION_CAVE_1F',
     'MAP_JOHTO_UNION_CAVE_1F', 'gJohtoUnionCave1F_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'HNS table unchanged'),
    # Johto batch 5
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gIlexForest', 'MAP_ILEX_FOREST',
     'MAP_JOHTO_ILEX_FOREST', 'gJohtoIlexForest_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute34', 'MAP_ROUTE34',
     'MAP_JOHTO_ROUTE34', 'gJohtoRoute34_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    # Johto batch 8
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute37', 'MAP_ROUTE37',
     'MAP_JOHTO_ROUTE37', 'gJohtoRoute37_Pilot', ['land_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gEcruteakCity', 'MAP_ECRUTEAK_CITY',
     'MAP_JOHTO_ECRUTEAK_CITY', 'gJohtoEcruteakCity_Pilot', ['fishing_mons'], 'day table; water left out (12 HNS slots); Rock Smash left out'),
    # Johto batch 18
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gTohjoFalls', 'MAP_TOHJO_FALLS_CAVERN',
     'MAP_JOHTO_TOHJO_FALLS_CAVERN', 'gJohtoTohjoFalls_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table'),
    # Johto batch 17
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gIcePath_1F', 'MAP_ICE_PATH_1F',
     'MAP_JOHTO_ICE_PATH_1F', 'gJohtoIcePath1F_Pilot', ['land_mons'], 'day table'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gMtMortar_1F_South', 'MAP_MT_MORTAR_1F_SOUTH',
     'MAP_JOHTO_MT_MORTAR_1F_SOUTH', 'gJohtoMtMortar1FSouth_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gMtMortar_1F_North', 'MAP_MT_MORTAR_1F_NORTH',
     'MAP_JOHTO_MT_MORTAR_1F_NORTH', 'gJohtoMtMortar1FNorth_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table'),
    # Johto batch 16
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gDarkCave_SouthSide', 'MAP_DARK_CAVE_SOUTH_SIDE',
     'MAP_JOHTO_DARK_CAVE_SOUTH_SIDE', 'gJohtoDarkCaveSouthSide_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'HNS table'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gDarkCave2', 'MAP_DARK_CAVE_NORTH_SIDE',
     'MAP_JOHTO_DARK_CAVE_NORTH_SIDE', 'gJohtoDarkCaveNorthSide_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table'),
    # Johto batch 15
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute27', 'MAP_ROUTE27',
     'MAP_JOHTO_ROUTE27', 'gJohtoRoute27_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute26', 'MAP_ROUTE26',
     'MAP_JOHTO_ROUTE26', 'gJohtoRoute26_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    # Johto batch 14
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute40', 'MAP_ROUTE40',
     'MAP_JOHTO_ROUTE40', 'gJohtoRoute40_Pilot', ['water_mons', 'fishing_mons'], 'day table'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute41', 'MAP_ROUTE41',
     'MAP_JOHTO_ROUTE41', 'gJohtoRoute41_Pilot', ['water_mons', 'fishing_mons'], 'day table'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gCianwoodCity', 'MAP_CIANWOOD_CITY',
     'MAP_JOHTO_CIANWOOD_CITY', 'gJohtoCianwoodCity_Pilot', ['fishing_mons'], 'day table; water left out (12 HNS slots); Rock Smash left out'),
    # Johto batch 13
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute45', 'MAP_ROUTE45',
     'MAP_JOHTO_ROUTE45', 'gJohtoRoute45_Pilot', ['land_mons', 'fishing_mons'], 'day table; water left out (12 HNS slots); Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gBlackthornCity', 'MAP_BLACKTHORN_CITY',
     'MAP_JOHTO_BLACKTHORN_CITY', 'gJohtoBlackthornCity_Pilot', ['fishing_mons'], 'day table; the HNS land table is all SPECIES_NONE; water left out (12 HNS slots); Rock Smash left out'),
    # Johto batch 12
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute44', 'MAP_ROUTE44',
     'MAP_JOHTO_ROUTE44', 'gJohtoRoute44_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute46', 'MAP_ROUTE46',
     'MAP_JOHTO_ROUTE46', 'gJohtoRoute46_Pilot', ['land_mons'], 'day table; Rock Smash left out'),
    # Johto batch 11
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute43', 'MAP_ROUTE43',
     'MAP_JOHTO_ROUTE43', 'gJohtoRoute43_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gLakeOfRage', 'MAP_LAKE_OF_RAGE',
     'MAP_JOHTO_LAKE_OF_RAGE', 'gJohtoLakeOfRage_Pilot', ['fishing_mons'], 'day table; water left out (12 HNS slots); Rock Smash left out'),
    # Johto batch 10
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute42', 'MAP_ROUTE42',
     'MAP_JOHTO_ROUTE42', 'gJohtoRoute42_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    # Johto batch 9
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute38', 'MAP_ROUTE38',
     'MAP_JOHTO_ROUTE38', 'gJohtoRoute38_Pilot', ['land_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute39', 'MAP_ROUTE39',
     'MAP_JOHTO_ROUTE39', 'gJohtoRoute39_Pilot', ['land_mons'], 'day table; Rock Smash left out'),
    # Hoenn batch 2
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute104', 'MAP_ROUTE104',
     'MAP_HOENN_ROUTE104', 'gHoennRoute104_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gPetalburgWoods', 'MAP_PETALBURG_WOODS',
     'MAP_HOENN_PETALBURG_WOODS', 'gHoennPetalburgWoods_Pilot', ['land_mons'], 'Emerald table unchanged'),
    # Hoenn batch 3
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute116', 'MAP_ROUTE116',
     'MAP_HOENN_ROUTE116', 'gHoennRoute116_Pilot', ['land_mons'], 'Emerald table unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRusturfTunnel', 'MAP_RUSTURF_TUNNEL',
     'MAP_HOENN_RUSTURF_TUNNEL', 'gHoennRusturfTunnel_Pilot', ['land_mons'], 'Emerald table unchanged'),
    # Hoenn batch 4
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute117', 'MAP_ROUTE117',
     'MAP_HOENN_ROUTE117', 'gHoennRoute117_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 5
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute110', 'MAP_ROUTE110',
     'MAP_HOENN_ROUTE110', 'gHoennRoute110_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gSlateportCity', 'MAP_SLATEPORT_CITY',
     'MAP_HOENN_SLATEPORT_CITY', 'gHoennSlateportCity_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 6
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute118', 'MAP_ROUTE118',
     'MAP_HOENN_ROUTE118', 'gHoennRoute118_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute111', 'MAP_ROUTE111',
     'MAP_HOENN_ROUTE111', 'gHoennRoute111_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables; Rock Smash left out'),
    # Hoenn batch 7
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute109', 'MAP_ROUTE109',
     'MAP_HOENN_ROUTE109', 'gHoennRoute109_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 8
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute112', 'MAP_ROUTE112',
     'MAP_HOENN_ROUTE112', 'gHoennRoute112_Pilot', ['land_mons'], 'Emerald table unchanged'),
    # Hoenn batch 9
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute113', 'MAP_ROUTE113',
     'MAP_HOENN_ROUTE113', 'gHoennRoute113_Pilot', ['land_mons'], 'Emerald table unchanged'),
    # Hoenn batch 10
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute114', 'MAP_ROUTE114',
     'MAP_HOENN_ROUTE114', 'gHoennRoute114_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables; Rock Smash left out'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute115', 'MAP_ROUTE115',
     'MAP_HOENN_ROUTE115', 'gHoennRoute115_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 11
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute119', 'MAP_ROUTE119',
     'MAP_HOENN_ROUTE119', 'gHoennRoute119_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 12
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute120', 'MAP_ROUTE120',
     'MAP_HOENN_ROUTE120', 'gHoennRoute120_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute121', 'MAP_ROUTE121',
     'MAP_HOENN_ROUTE121', 'gHoennRoute121_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gLilycoveCity', 'MAP_LILYCOVE_CITY',
     'MAP_HOENN_LILYCOVE_CITY', 'gHoennLilycoveCity_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 15
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute108', 'MAP_ROUTE108',
     'MAP_HOENN_ROUTE108', 'gHoennRoute108_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 14
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute105', 'MAP_ROUTE105',
     'MAP_HOENN_ROUTE105', 'gHoennRoute105_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute106', 'MAP_ROUTE106',
     'MAP_HOENN_ROUTE106', 'gHoennRoute106_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gDewfordTown', 'MAP_DEWFORD_TOWN',
     'MAP_HOENN_DEWFORD_TOWN', 'gHoennDewfordTown_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute107', 'MAP_ROUTE107',
     'MAP_HOENN_ROUTE107', 'gHoennRoute107_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Hoenn batch 13
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute122', 'MAP_ROUTE122',
     'MAP_HOENN_ROUTE122', 'gHoennRoute122_Pilot', ['water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    ('pokeemerald', '731ad5bfd6e6f265508d0efcca0ba42f9dcf5881', 'gRoute123', 'MAP_ROUTE123',
     'MAP_HOENN_ROUTE123', 'gHoennRoute123_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'Emerald tables unchanged'),
    # Johto batch 7
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute35', 'MAP_ROUTE35',
     'MAP_JOHTO_ROUTE35', 'gJohtoRoute35_Pilot', ['land_mons', 'water_mons', 'fishing_mons'], 'day table; Rock Smash left out'),
    ('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809', 'gRoute36', 'MAP_ROUTE36',
     'MAP_JOHTO_ROUTE36', 'gJohtoRoute36_Pilot', ['land_mons'], 'day table; Rock Smash left out'),
]
# The two western Safari habitats have no Surf or fishing slots.
for area in ('Low_Mid', 'Low_Left', 'Low_Right', 'Top_Mid', 'Top_Left', 'Top_Right'):
    fields = ['land_mons'] if area.endswith('_Left') else ['land_mons', 'water_mons', 'fishing_mons']
    TABLES.append(('HNS_modern', 'bf25b6ecd23c009b899da570d62a210f35e01809',
                   f'gSafariZone_{area}0', f'MAP_SAFARI_ZONE_{area.upper()}',
                   f'MAP_JOHTO_SAFARI_ZONE_{area.upper()}', f'gJohtoSafariZone_{area}_Pilot',
                   fields, 'Safari habitat slots unchanged'))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--references', type=Path, required=True, help='folder holding the pokeemerald and HNS_modern checkouts')
    p.add_argument('--out', type=Path, default=ROOT / 'games/super-fire-red/hack-data/region_pilot_encounters.json')
    a = p.parse_args()
    rows = []
    for repo, commit, label, source_map, target_map, target_label, fields, reason in TABLES:
        group = json.loads((a.references / repo / 'src/data/wild_encounters.json').read_text(encoding='utf-8'))['wild_encounter_groups'][0]
        source = next(e for e in group['encounters'] if e['base_label'] == label and e['map'] == source_map)
        row = {'map': target_map, 'base_label': target_label}
        for field in fields:
            mons = source[field]['mons'][:SLOTS[field]]
            if len(mons) != SLOTS[field] or any(m['species'] == 'SPECIES_NONE' for m in mons):
                raise ValueError(f'{label} {field}: expected {SLOTS[field]} real species')
            if field == 'water_mons' and len(source[field]['mons']) > SLOTS[field] and len({json.dumps(m) for m in source[field]['mons']}) != 1:
                raise ValueError('water slots differ; truncating to 5 would change the table')
            row[field] = {'encounter_rate': source[field]['encounter_rate'], 'mons': mons}
        rows.append({'source': {'repository': repo, 'commit': commit, 'label': label, 'map': source_map, 'note': reason}, 'row': row})
    a.out.write_text(json.dumps({'scope': 'Region pilot maps only; appended by balance_encounters.py', 'tables': rows},
                                ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(rows)} pilot tables -> {a.out}')


if __name__ == '__main__':
    main()
