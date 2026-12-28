"""Save after two regional victories, then inspect the flash data on a fresh boot."""
import re

import test_dewford_journey as driver
from test_sea_routes import run_cases


def add_save_check(hook, variable, stage, opponents):
    headers = '#include "save.h"\n#include "event_data.h"\n#include "battle_setup.h"\n#include "constants/opponents.h"\n'
    marker = '            gPilotResult[0] = sCoastIndex;'
    hook = driver.replace_once(hook, marker, """
            SaveMapView();
            if (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK)
                gPilotResult[7] = 12;
""" + marker)
    start = '    SetMainCallback2(CB2_NewGame);'
    checks = '\n'.join(f'        if (FlagGet(GetTrainerFlagId({trainer}))) gPilotResult[1] |= {1 << i};'
                       for i, trainer in enumerate(opponents))
    return headers + driver.replace_once(hook, start, f"""
    if (gPilotCase == 2)
    {{
        if (LoadGameSave(SAVE_NORMAL) != SAVE_STATUS_OK)
            gPilotResult[7] = 13;
        else if (VarGet({variable}) == {stage})
            gPilotResult[0] = 1;
{checks}
        gPilotStage = 3;
        return;
    }}
""" + start)


def verify_save(build, out):
    run_cases(build, out, 2)
    match = re.search(r'case=2 stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert match, 'Missing flash reload result'
    row = bytes.fromhex(match[1])
    assert row[:2] == bytes([1, 3]) and not row[7], list(row[:8])
