"""Save Alphas in PC storage, reload, evolve one, save and reload the party."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_interior_save import BOOT
from test_victory_road import run_paths

HEADERS = """
#include "fieldmap.h"
#include "save.h"
#include "overworld.h"
#include "pokemon_storage_system.h"
#include "evolution_scene.h"
#include "random.h"
#include "constants/items.h"
"""

HELPERS = """
static EWRAM_DATA u16 sEvolutionFrames = 0;

static void RecordAlpha(struct Pokemon *mon, u8 at)
{
    u8 i;
    gPilotResult[at++] = IsAlphaMon(mon);
    gPilotResult[at++] = IsMonShiny(mon);
    gPilotResult[at++] = GetMonData(mon, MON_DATA_SANITY_IS_BAD_EGG);
    for (i = 0; i < 6; i++)
        gPilotResult[at++] = GetMonData(mon, MON_DATA_HP_IV + i);
    for (i = 0; i < 4; i++)
        gPilotResult[at++] = GetMonData(mon, MON_DATA_PERSONALITY) >> (8 * i);
    for (i = 0; i < 4; i++)
        gPilotResult[at++] = GetMonData(mon, MON_DATA_OT_ID) >> (8 * i);
}

static void FillStorage(void)
{
    u8 i;
    struct Pokemon mon;
    u32 ot = GetMonData(gPlayerParty, MON_DATA_OT_ID);
    u32 pid = ((ot >> 16) ^ ot) << 16;
    for (i = 1; i < PARTY_SIZE; i++)
        CreateMon(&gPlayerParty[i], SPECIES_RATTATA, 5, 0, FALSE, 0, OT_ID_PLAYER_ID, 0);
    CalculatePlayerPartyCount();
    for (i = 0; i < 3; i++)
    {
        CreateMon(&mon, SPECIES_PIKACHU, 43, 0, TRUE, pid ^ (i ? 0x12000000 : 0), OT_ID_PLAYER_ID, 0);
        SeedRng(1);
        if (i != 2)
            ApplyAlphaTraits(&mon, i == 0 ? 3 : 0);
        RecordAlpha(&mon, 16 + 17 * i);
        if (GiveMonToPlayer(&mon) != MON_GIVEN_TO_PC)
            gPilotResult[7] = 11;
    }
}

static void AfterAlphaEvolution(void)
{
    gPilotResult[10] = 1;
    SetMainCallback2(CB2_ReturnToField);
}
"""

EVOLVE = """
    if (gPilotCase == 2 && sEvolutionFrames && !gPilotResult[10])
    {
        sEvolutionFrames++;
        gPilotKeys = sEvolutionFrames % 16 == 0 ? A_BUTTON : 0;
        if (sEvolutionFrames % 100 == 0 && sEvolutionFrames < 1600)
            gPilotShot = 20 + sEvolutionFrames / 100;
        return;
    }
"""

VISIT = """
        if (gPilotCase == 2 && !sEvolutionFrames)
        {
            u8 i;
            u16 target;
            for (i = 0; i < 3; i++)
            {
                struct Pokemon *mon = &gPlayerParty[1 + i];
                BoxMonToMon(GetBoxedMonPtr(0, i), mon);
                ZeroBoxMonAt(0, i);
                RecordAlpha(mon, 16 + 17 * i);
            }
            target = GetEvolutionTargetSpecies(&gPlayerParty[1], EVO_MODE_ITEM_USE, ITEM_THUNDER_STONE);
            if (target != SPECIES_RAICHU)
            {
                gPilotResult[7] = 13;
                gPilotStage = 3;
                return;
            }
            sEvolutionFrames = 1;
            gCB2_AfterEvolution = AfterAlphaEvolution;
            BeginEvolutionScene(&gPlayerParty[1], target, FALSE, 1);
            return;
        }
        if (gPilotCase == 1)
            FillStorage();
        if (gPilotCase == 3)
        {
            u8 i;
            for (i = 0; i < 3; i++)
            {
                RecordAlpha(&gPlayerParty[i+1], 16 + 17 * i);
                if (GetBoxMonDataAt(0, i, MON_DATA_SPECIES) != SPECIES_NONE ||
                    GetMonData(&gPlayerParty[i+1], MON_DATA_SPECIES) != (i ? SPECIES_PIKACHU : SPECIES_RAICHU))
                    gPilotResult[7] = 14;
            }
        }
        else
        {
            SaveMapView();
            if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                gPilotResult[7] = 12;
        }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'alpha-save'
    out.mkdir(exist_ok=True)
    hook = HEADERS + driver.replace_once(driver.HOOK, '    SetMainCallback2(CB2_NewGame);',
                                         BOOT.replace('!(gPilotCase & 1)', 'gPilotCase > 1'))
    for marker, code in [('static void CoastBoot(void)', HELPERS),
                         ('    if (gMain.callback1 != CB1_Overworld) return;', EVOLVE),
                         ('        if (step->shot) gPilotShot = step->shot;', VISIT)]:
        hook = driver.replace_once(hook, marker, code + marker)
    with patch.object(driver, 'HOOK', hook):
        run_paths(build, out, [[('MAP_HOENN_DEWFORD_TOWN', 2, 11)]] * 3)
    rows = [bytes.fromhex(raw) for raw in re.findall(r'stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())]
    assert len(rows) == 3 and rows[1][10] == 1
    assert rows[0][16:67] == rows[1][16:67] == rows[2][16:67]
    for i, expected in enumerate(((1, 1, 0, 3), (1, 0, 0, 1), (0, 0, 0, 0))):
        slot = rows[2][16+17*i:33+17*i]
        assert (*slot[:3], slot[3:9].count(31)) == expected, slot
    print('PASS PC, two flash reloads, Thunder Stone evolution, three identities')


if __name__ == '__main__':
    main()
