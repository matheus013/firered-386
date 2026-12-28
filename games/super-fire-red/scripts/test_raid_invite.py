"""Choose YES and NO in land raid prompts with Hardcore active in mGBA."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_sea_routes import run_cases

PREP = """
    Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);
    Nuzlocke_Start();
    FlagSet(FLAG_SYS_GAME_CLEAR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
"""

HEADERS = """
#include "alpha.h"
#include "nuzlocke.h"
#include "event_data.h"
#include "game_settings.h"
"""

AREA = """
static void RecordArea(void)
{
    u8 area = GetCurrentRegionMapSectionId();
    gPilotResult[15] = Nuzlocke_IsActive();
    gPilotResult[16] = !!(gSaveBlock2Ptr->challenge.encounters[area / 8] & (1 << (area % 8)));
    gPilotResult[17] = gAlphaEncounter;
    gPilotResult[18] = gAlphaStars;
}
"""

FIELD = """
    if (!gPilotResult[8])
    {
        if (arrived && field && sCoastFrames > 150)
        {
            ZeroEnemyPartyMons();
            CreateMon(gEnemyParty, SPECIES_RATTATA, 10, 0, FALSE, 0, OT_ID_PLAYER_ID, 0);
            StartLandWildBattle();
            gPilotResult[8] = gAlphaEncounter;
            gPilotResult[9] = gAlphaStars;
            sCoastFrames = 0;
        }
        return;
    }
    if (sCoastFrames == 200)
    {
        gPilotShot = 21;
        gPilotResult[10] = !field;
    }
    if (sCoastFrames > 220 && sCoastFrames % 16 == 0 && !field)
        gPilotKeys = (gPilotCase & 1) ? B_BUTTON : A_BUTTON;
    if (sCoastFrames > 450 && field)
    {
        RecordArea();
        gPilotShot = 22;
        gPilotStage = 3;
    }
    return;
"""

BATTLE = """
    if (gMain.inBattle)
    {
        gPilotResult[11] = 1;
        gPilotKeys = 0;
        if (++sCoastFrames > 1100)
        {
            RecordArea();
            gPilotShot = 23;
            gPilotStage = 3;
        }
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--ptbr', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('invite-pt' if args.ptbr else 'invite-en')
    out.mkdir(exist_ok=True)
    hook = HEADERS + driver.HOOK
    for anchor, code in [('static void CoastBoot(void)', AREA),
                         ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE),
                         ('    if (arrived && field && surf == step->surfing)', FIELD)]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    setup = HEADERS + driver.SETUP
    setup = setup.rstrip().removesuffix('}') + PREP
    if args.ptbr:
        setup += '    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);\n'
    files = [build / 'src' / name for name in ('main.c', 'overworld.c', 'battle_setup.c')]
    originals = [p.read_text() for p in files]
    try:
        with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup + '}\n'):
            driver.instrument(build, [])
        forced = driver.replace_once(originals[2], 'AlphaPrepareEncounter(Random() & 511);',
                                     'AlphaPrepareEncounter(gPilotCase <= 2 ? 1 : 0);')
        files[2].write_text('extern volatile unsigned int gPilotCase;\n' + forced)
        run_cases(build, out, 4)
    finally:
        for path, source in zip(files, originals):
            path.write_text(source)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert len(records) == 4, records
    for case, raw in records:
        row = bytes.fromhex(raw)
        accepted = int(case) % 2 == 0
        raid = 3 if int(case) <= 2 else 4
        print(case, list(row[:19]))
        assert row[7:12] == bytes([0, raid, 3, 1, accepted])
        assert row[15:19] == bytes([1, accepted, raid if accepted else 0, 3 if accepted else 0])


if __name__ == '__main__':
    main()
