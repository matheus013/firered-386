"""Exercise Kanto static encounters in isolated mGBA checkpoints."""
import argparse
import re
from pathlib import Path
from unittest.mock import patch

import test_dewford_journey as driver
TALK = """
    if (sCoastFrames < 950)
    {
        if (!gPilotResult[8])
        {
            if (sCoastFrames % 50 == 10) gPilotKeys = DPAD_UP;
            if (sCoastFrames >= 75 && sCoastFrames % 25 == 0) gPilotKeys = A_BUTTON;
            if (sCoastFrames % 100 == 0) gPilotShot = 10 + sCoastFrames / 100;
        }
        else if (sCoastFrames % 12 == 0) gPilotKeys = B_BUTTON;
        return;
    }
"""
from test_red_gyarados import BATTLE
from test_victory_road import run_paths

SITES = [
    ('SEAFOAM_ISLANDS_B4F', 9, 3, 'ARTICUNO', 144),
    ('POWER_PLANT', 5, 12, 'ZAPDOS', 145),
    ('MT_EMBER_SUMMIT', 9, 7, 'MOLTRES', 146),
    ('CERULEAN_CAVE_B1F', 7, 13, 'MEWTWO', 150),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable build')
    out = build/'kanto-legends'
    out.mkdir(exist_ok=True)
    flags = ', '.join('FLAG_FOUGHT_'+name for _, _, _, name, _ in SITES)
    paths = [[('MAP_'+name, x, y)] for name, x, y, _, _ in SITES] * 2
    hook = '#include "event_data.h"\n' + driver.HOOK
    for anchor, code in [
        ('    if (gMain.callback1 != CB1_Overworld) return;', BATTLE),
        ('    if (arrived && field && surf == step->surfing)', TALK),
        ('            gPilotResult[0] = sCoastIndex;', """
            static const u16 flags[] = {""" + flags + """};
            gPilotResult[13] = FlagGet(flags[(gPilotCase-1)%4]);
            gPilotResult[14] = gPlayerPartyCount;
"""),
    ]:
        hook = driver.replace_once(hook, anchor, code + anchor)
    setup = '#include "item.h"\n' + driver.SETUP.replace('MOVE_SURF', 'MOVE_ROCK_SLIDE')
    setup = driver.replace_once(setup, '    WarpIntoMap();', """    WarpIntoMap();
    AddBagItem(ITEM_MASTER_BALL, 1);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
""")
    controller = build/'src/battle_controller_player.c'
    original = controller.read_text()
    player = '#include "constants/items.h"\nextern volatile unsigned int gPilotCase;\n' + original
    for name, body in [('Action', 'BtlController_EmitTwoReturnValues(1,gPilotCase <= 4 ? B_ACTION_USE_MOVE : B_ACTION_USE_ITEM,0);'),
                       ('Move', 'BtlController_EmitTwoReturnValues(1,10,1<<8);'),
                       ('Item', 'gSpecialVar_ItemId = ITEM_MASTER_BALL; BtlController_EmitOneReturnValue(1,ITEM_MASTER_BALL);')]:
        anchor = 'static void PlayerHandleChoose'+name+'(void)\n{'
        start = player.index(anchor)
        end = player.index('\n}', start)
        player = player[:start] + anchor + '\n    ' + body + '\n    PlayerBufferExecCompleted();' + player[end:]
    controller.write_text(player)
    try:
        with patch.object(driver, 'HOOK', hook), patch.object(driver, 'SETUP', setup):
            run_paths(build, out, paths, timeout=300)
    finally:
        controller.write_text(original)
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    for i, raw in records:
        row = list(bytes.fromhex(raw))
        caught = int(i) > 4
        species = SITES[(int(i)-1)%4][-1]
        assert row[8:10] == [2, species], (i, row[:15])
        assert row[12:15] == ([7, 1, 2] if caught else [1, 0, 1]), (i, row[:15])


if __name__ == '__main__':
    main()
