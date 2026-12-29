"""Exercise Alpha generation and party handoff in a disposable mGBA build."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
from test_victory_road import run_paths


CHECK = """
    {
        extern u8 gPilotResult[];
        static const u16 species[] = {SPECIES_MEW, SPECIES_UNOWN, SPECIES_WURMPLE, SPECIES_PIKACHU};
        struct Pokemon mon;
        u32 ot = GetMonData(&gPlayerParty[0], MON_DATA_OT_ID);
        u8 i, j, perfect, fateful = TRUE, ribbons = 3;
        for (i = 0; i < 12; i++)
        {
            u16 kind = species[i % 4];
            u32 pid = ((ot >> 16) ^ ot) << 16;
            u32 after;
            pid ^= 0x31413141u;
            if (i < 8)
                pid ^= 0x12000000u;
            CreateMon(&mon, kind, 45, 0, TRUE, pid, OT_ID_PLAYER_ID, 0);
            SetMonData(&mon, MON_DATA_MODERN_FATEFUL_ENCOUNTER, &fateful);
            SetMonData(&mon, MON_DATA_UNUSED_RIBBONS, &ribbons);
            if (IsAlphaMon(&mon))
                gPilotResult[7] = 1;
            // Seed 0 forces promotion; seed 1 misses for every star count.
            SeedRng(i < 4 ? 0 : 1);
            ApplyAlphaTraits(&mon, i % 4);
            after = GetMonData(&mon, MON_DATA_PERSONALITY);
            ApplyAlphaTraits(&mon, 3);
            if (!IsAlphaMon(&mon) || GetMonData(&mon, MON_DATA_PERSONALITY) != after
                || GetMonData(&mon, MON_DATA_SPECIES) != kind || !GetMonData(&mon, MON_DATA_MODERN_FATEFUL_ENCOUNTER)
                || (GetMonData(&mon, MON_DATA_UNUSED_RIBBONS) & 7) != ribbons)
                gPilotResult[7] = 2;
            if (after % 25 != pid % 25 || (u8)after != (u8)pid
                || (kind == SPECIES_UNOWN && GET_UNOWN_LETTER(after) != GET_UNOWN_LETTER(pid))
                || (kind == SPECIES_WURMPLE && ((after >> 16) % 10 < 5) != ((pid >> 16) % 10 < 5)))
                gPilotResult[7] = 3;
            perfect = 0;
            for (j = 0; j < NUM_STATS; j++)
                perfect += GetMonData(&mon, MON_DATA_HP_IV + j) == 31;
            if (perfect != (i % 4 ? i % 4 : 1) || GetMonData(&mon, MON_DATA_HP) != GetMonData(&mon, MON_DATA_MAX_HP))
                gPilotResult[7] = 4;
            if (GiveMonToPlayer(&mon) != MON_GIVEN_TO_PARTY || !IsAlphaMon(&gPlayerParty[1])
                || GetMonData(&gPlayerParty[1], MON_DATA_OT_ID) != ot
                || IsMonShiny(&gPlayerParty[1]) != (i < 4 || i >= 8)
                || (i >= 4 && after != pid))
                gPilotResult[7] = 5;
            ZeroMonData(&gPlayerParty[1]);
            CalculatePlayerPartyCount();
            gPilotResult[24]++;
        }
    }
"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build / 'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable, compiled build')
    out = build / 'alpha-traits'
    out.mkdir(exist_ok=True)
    setup = '#include "random.h"\n' + driver.SETUP.rstrip().removesuffix('}') + CHECK + '}\n'
    with patch.object(driver, 'SETUP', setup):
        run_paths(build, out, [[('MAP_HOENN_DEWFORD_TOWN', 2, 11)]])
    row = bytes.fromhex(re.search(r'stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())[1])
    assert row[24] == 12
    print('PASS 12 Alpha and raid generation checks')
