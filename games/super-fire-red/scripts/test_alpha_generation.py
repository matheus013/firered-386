"""Exercise seeded Alpha, horde and raid generation inside a disposable mGBA ROM."""
import argparse
from pathlib import Path
import re

from test_dewford_journey import GAME, replace_once
from test_sea_routes import run_cases

HOOK = r"""
#include "alpha.h"
#include "event_data.h"
#include "game_settings.h"
#include "new_game.h"
#include "nuzlocke.h"
#include "pokedex.h"
#include "constants/maps.h"
#include "pokemon.h"
#include "string_util.h"

EWRAM_DATA volatile u32 gPilotCase = 0, gPilotStage = 0, gPilotShot = 0;
EWRAM_DATA volatile u16 gPilotKeys = 0;
EWRAM_DATA u8 gPilotResult[128] = {0};

static const u16 sAllowedLegends[] = {
    SPECIES_ARTICUNO, SPECIES_ZAPDOS, SPECIES_MOLTRES, SPECIES_MEWTWO,
    SPECIES_RAIKOU, SPECIES_ENTEI, SPECIES_SUICUNE, SPECIES_LUGIA, SPECIES_HO_OH,
    SPECIES_REGIROCK, SPECIES_REGICE, SPECIES_REGISTEEL, SPECIES_LATIAS,
    SPECIES_LATIOS, SPECIES_KYOGRE, SPECIES_GROUDON, SPECIES_RAYQUAZA
};

static u8 CheckEncounter(u16 roll, u8 mode, u8 stars)
{
    u8 i, perfect = 0;
    struct Pokemon *boss = &gEnemyParty[mode == 2 ? 2 : 0];
    u16 species;
    ZeroEnemyPartyMons();
    CreateMon(gEnemyParty, SPECIES_RATTATA, 10, 0, FALSE, 0, OT_ID_PLAYER_ID, 0);
    AlphaPrepareEncounter(roll);
    species = GetMonData(boss, MON_DATA_SPECIES);
    gPilotResult[2] = mode;
    gPilotResult[3] = gAlphaEncounter;
    gPilotResult[4] = stars;
    gPilotResult[5] = gAlphaStars;
    gPilotResult[6] = species;
    gPilotResult[7] = species >> 8;
    if (mode != gAlphaEncounter || stars != gAlphaStars) return 1;
    if (IsAlphaMon(boss) != (mode != 0)) return 2;
    if (!species || GetMonData(boss, MON_DATA_SANITY_IS_BAD_EGG)) return 3;
    if (mode != 0)
    {
        for (i = MON_DATA_HP_IV; i <= MON_DATA_SPDEF_IV; i++)
            if (GetMonData(boss, i) == 31) perfect++;
        if (perfect < (mode == ALPHA_LEGENDARY_RAID ? 5 : mode == ALPHA_HORDE ? 3 : stars >= 2 ? 4 : stars ? 3 : 2)) return 4;
    }
    if (mode == ALPHA_HORDE)
    {
        for (i = 0; i < 2; i++)
        {
            struct Pokemon *guard = &gEnemyParty[i];
            if (GetMonData(guard, MON_DATA_SPECIES) != species
                || IsAlphaMon(guard) || IsMonShiny(guard)) return 8;
        }
    }
    if (mode == ALPHA_LEGENDARY_RAID && GetMonData(boss, MON_DATA_LEVEL) != 85) return 9;
    if (mode != ALPHA_LEGENDARY_RAID)
        return species != SPECIES_RATTATA ? 5 : 0;
    for (i = 0; i < ARRAY_COUNT(sAllowedLegends); i++)
    {
        if (sAllowedLegends[i] == species)
        {
            gPilotResult[16+i] |= 1 << gPilotResult[10];
            return 0;
        }
    }
    return 6;
}

#define CHECK(roll, mode, stars) do { \
    gPilotResult[1]++; \
    gPilotResult[0] = CheckEncounter(roll, mode, stars); \
    if (gPilotResult[0]) return; \
} while (0)

static void RunGenerationCases(void)
{
    static const u16 maps[] = {
        MAP_ROUTE1, MAP_SEAFOAM_ISLANDS_1F, MAP_CERULEAN_CAVE_1F, MAP_JOHTO_ROUTE29,
        MAP_JOHTO_ROUTE43, MAP_HOENN_ROUTE101, MAP_HOENN_RUSTURF_TUNNEL, MAP_HOENN_ROUTE119
    };
    u16 i;
    GameSettings_ChooseRandomizer(gPilotCase == 2);
    if (GameSettings_IsRandomizer() != (gPilotCase == 2))
    {
        gPilotResult[0] = 7;
        return;
    }
    FlagClear(FLAG_SYS_GAME_CLEAR);
    CHECK(0, 0, 0);
    FlagSet(FLAG_BADGE01_GET);
    CHECK(12, 0, 0);
    FlagSet(FLAG_BADGE02_GET);
    CHECK(12, 1, 0);
    CHECK(0, 3, 1);
    FlagSet(FLAG_BADGE03_GET);
    CHECK(4, 2, 0);
    CHECK(1, 3, 1);
    FlagSet(FLAG_BADGE04_GET);
    CHECK(1, 3, 1);
    FlagSet(FLAG_BADGE05_GET);
    CHECK(1, 3, 2);
    FlagClear(FLAG_BADGE03_GET);
    FlagSet(FLAG_BADGE06_GET);
    CHECK(1, 3, 2);
    FlagClear(FLAG_BADGE04_GET);
    FlagClear(FLAG_BADGE05_GET);
    CHECK(4, 2, 0);
    FlagClear(FLAG_BADGE02_GET);
    CHECK(0, 3, 1);
    FlagSet(FLAG_BADGE02_GET);
    FlagSet(FLAG_BADGE03_GET);
    FlagSet(FLAG_BADGE04_GET);
    FlagSet(FLAG_BADGE05_GET);
    FlagSet(FLAG_BADGE07_GET);
    FlagSet(FLAG_BADGE08_GET);
    CHECK(0, 3, 2);
    FlagSet(FLAG_SYS_GAME_CLEAR);
    CHECK(1, 3, 3);
    for (i = 0; i < 512; i++)
    {
        u16 map = maps[i % ARRAY_COUNT(maps)];
        gPilotResult[10] = i % ARRAY_COUNT(maps);
        gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(map);
        gSaveBlock1Ptr->location.mapNum = MAP_NUM(map);
        gPilotResult[0] = CheckEncounter(0, 4, 3);
        if (gPilotResult[0]) return;
    }
    CHECK(28, 0, 0);
    gPilotResult[8] = 1;
    // Deliberately use a different guard to prove only the leader counts.
    gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(MAP_ROUTE1);
    gSaveBlock1Ptr->location.mapNum = MAP_NUM(MAP_ROUTE1);
    Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);
    Nuzlocke_Start();
    ZeroEnemyPartyMons();
    CreateMon(gEnemyParty, SPECIES_RATTATA, 10, 0, FALSE, 0, OT_ID_PLAYER_ID, 0);
    AlphaPrepareEncounter(4);
    CreateMon(gEnemyParty, SPECIES_PIDGEY, 10, 0, FALSE, 0, OT_ID_PLAYER_ID, 0);
    GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_PIDGEY), FLAG_SET_SEEN);
    GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_PIDGEY), FLAG_SET_CAUGHT);
    Nuzlocke_OnBattleStart();
    gPilotResult[9] = 10;
    if (!Nuzlocke_CanCatch()) return;
    Nuzlocke_OnBattleStart();
    gPilotResult[9] = 11;
    if (Nuzlocke_CanCatch()) return;
    Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);
    Nuzlocke_Start();
    GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_RATTATA), FLAG_SET_SEEN);
    GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_RATTATA), FLAG_SET_CAUGHT);
    Nuzlocke_OnBattleStart();
    gPilotResult[9] = 12;
    if (Nuzlocke_CanCatch()) return;
    CreateMon(&gEnemyParty[2], SPECIES_SPEAROW, 10, 0, FALSE, 0, OT_ID_PLAYER_ID, 0);
    Nuzlocke_OnBattleStart();
    gPilotResult[9] = 13;
    if (!Nuzlocke_CanCatch()) return;
    gPilotResult[9] = 1;
}

static void AlphaFixture(void)
{
    static const u8 name[] = _("TEST");
    if (!gPilotCase || gPilotStage) return;
    gPilotStage = 1;
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    NewGameInitData();
    SeedRng(1234);
    RunGenerationCases();
    gPilotStage = 3;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == GAME or not (build / 'pokefirered.elf').exists():
        parser.error('Provide a disposable compiled copy')
    out = build / 'alpha-generation'
    out.mkdir(exist_ok=True)
    main_c = build / 'src/main.c'
    source = main_c.read_text()
    anchor = 'static void InitMainCallbacks(void)\n{'
    instrumented = replace_once(source, anchor, HOOK + '\n' + anchor)
    instrumented = replace_once(instrumented, 'SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);',
                                'SetMainCallback2(AlphaFixture);')
    try:
        main_c.write_text(instrumented)
        run_cases(build, out, 2)
    finally:
        main_c.write_text(source)
    results = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert [case for case, _ in results] == ['1', '2'], results
    for case, raw in results:
        row = bytes.fromhex(raw)
        assert row[0] == 0 and row[1] == 14 and row[8:10] == bytes([1, 1]), (case, list(row[:10]))
        assert row[16:33] == bytes([6, 3, 1, 4, 8, 8, 16, 16, 8, 64, 64, 64, 160, 32, 128, 64, 32]), (case, list(row[16:33]))
        print(f'PASS randomizer={int(case)-1}: 14 boundary cases, 512 legendary raids, all 17 in expected habitats, Hardcore leader and duplicates')


if __name__ == '__main__':
    main()
