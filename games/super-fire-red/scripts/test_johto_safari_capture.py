"""Walk through the Johto Safari gate, then throw real Safari Balls until a capture."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_safari import DIR
from test_sea_routes import run_cases

START = ('MAP_JOHTO_SAFARI_ZONE_ENTERANCE', 14, 1)
HABITAT = 'MAP_JOHTO_SAFARI_ZONE_LOW_MID'


def route():
    steps = [('UP', 'POS', START[0], 14, 0, 0), ('UP', 'MAP', HABITAT, 18, 29, 0)]
    x, y = 18, 29
    for token in ('L1 U1 L2 U6 R5 U3' + ' R2 L2' * 30).split():
        key, dx, dy = DIR[token[0]]
        for _ in range(int(token[1:])):
            x, y = x + dx, y + dy
            steps.append((key, 'POS', HABITAT, x, y, 0))
    return steps


BATTLE = r"""
    if (gMain.inBattle)
    {
        u16 species = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES);
        if (!(gBattleTypeFlags & BATTLE_TYPE_SAFARI))
        {
            gPilotResult[7] = 2;
            gPilotStage = 3;
            return;
        }
        gPilotResult[8] = 1;
        gPilotResult[9] = species;
        gPilotResult[10] = species >> 8;
        if (++sCoastFrames == 320)
            gPilotShot = 51;
        if (gBattlescriptCurrInstr && *gBattlescriptCurrInstr == 0xF3)
        {
            gPilotShot = 52;
            gPilotKeys = sCoastFrames % 8 < 3 ? B_BUTTON : 0;
        }
        else
            gPilotKeys = sCoastFrames % 8 < 3 ? A_BUTTON : 0;
        return;
    }
    if (gPilotResult[8])
    {
        gPilotResult[8] = 0;
        gPilotResult[11] = gBattleOutcome;
        gPilotResult[12] = gNumSafariBalls;
        gPilotResult[13] = gPlayerPartyCount;
        gPilotResult[14] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES);
        gPilotResult[15] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES) >> 8;
        gPilotKeys = 0;
        sCoastIdle = sCoastFrames = 0;
    }
    if (gPilotResult[11] == B_OUTCOME_CAUGHT && gMain.callback1 == CB1_Overworld
        && !ArePlayerFieldControlsLocked() && !gPaletteFade.active)
    {
        gPilotShot = 53;
        gPilotStage = 3;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build / ('safari-before' if args.baseline else 'safari-capture')
    out.mkdir(exist_ok=True)
    setup = driver.SETUP.replace('VarSet(VAR_REPEL_STEP_COUNT, 60000);', 'gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = '#include "safari_zone.h"\n' + driver.replace_once(driver.HOOK, anchor, BATTLE + anchor)
    with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
        driver.instrument(build, route(), START)
    run_cases(build, out, 1)
    log = (out/'emulator.log').read_text()
    row = bytes.fromhex(re.search(r'case=1 stage=3 text=([0-9a-f]+)', log)[1])
    assert not row[7], list(row[:16])
    if args.baseline:
        assert row[11] == 0 and int.from_bytes(row[:2], 'little') == len(route()) + 1
    else:
        assert row[11] == 7 and 0 < row[12] < 30 and row[13] == 2, list(row[:16])
        assert row[9:11] == row[14:16] and any(row[9:11]), list(row[:16])
    print('PASS', list(row[:16]))


if __name__ == '__main__':
    main()
