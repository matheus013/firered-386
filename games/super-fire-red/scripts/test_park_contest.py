"""Use a Master Ball on each contest entry and check the prize in mGBA."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch

import test_dewford_journey as driver
from test_johto_legends import TALK
from test_national_park import PARK
from test_red_gyarados import BATTLE
from test_victory_road import run_paths

CASES = [(6, 9, 12, 25), (15, 6, 127, 30), (24, 9, 123, 35)]
CHECK = """
            gPilotResult[13] = VarGet(VAR_TEMP_E);
            gPilotResult[14] = BagGetQuantityByItemId(ITEM_NET_BALL);
            gPilotResult[15] = GetMonData(&gPlayerParty[1], MON_DATA_SPECIES);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    build = parser.parse_args().build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable compiled copy with DEWFORD_ACTIVE unset')
    out = build/'park-contest'
    out.mkdir(exist_ok=True)
    hook = '#include "event_data.h"\n#include "item.h"\n#include "constants/items.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE),
        ('    if (arrived && field && surf == step->surfing)', TALK),
        ('            gPilotResult[0] = sCoastIndex;', CHECK),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    setup = '#include "item.h"\n#include "constants/items.h"\n' + driver.SETUP.rstrip().removesuffix('}')
    setup += """
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
}
"""
    controller = build/'src/battle_controller_player.c'
    original = controller.read_bytes()
    player = '#include "constants/items.h"\n' + original.decode().replace('\r\n', '\n')
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,B_ACTION_USE_ITEM,0);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    try:
        controller.write_text(player)
        with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
            run_paths(build, out, [[(PARK, x, y)] for x,y,_,_ in CASES])
    finally:
        controller.write_bytes(original)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert len(records) == len(CASES)
    for (_, data), (_, _, species, level) in zip(records, CASES):
        row = list(bytes.fromhex(data))
        assert row[8:10] == [2, species] and row[11:16] == [level, 7, 1, 3, species], row[:16]
    print('PASS three contest catches and rewards')


if __name__ == '__main__':
    main()
