"""Native battle screenshots. Build in WSL with --prepare, run on target with --run."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image

GAME = Path(__file__).resolve().parents[1]
BOOT = r"""
#include "new_game.h"
#include "malloc.h"
#include "pokemon.h"
#include "battle.h"
#include "game_settings.h"
#include "overworld.h"
#include "constants/maps.h"
#include "constants/moves.h"
#include "load_save.h"
#include "string_util.h"
#include "random.h"
extern void CB2_InitBattle(void);
static void WildIdle(void) {}
static void WildBoot(void)
{
    static const u8 name[] = _("TEST");
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName,name);
    StringCopy(gSaveBlock1Ptr->rivalName,name);
    NewGameInitData();
    InitHeap(gHeap,HEAP_SIZE);
    SeedRng(721);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed=2;
    gMapHeader=*Overworld_GetMapHeaderByGroupAndId(MAP_GROUP(MAP_ROUTE1),MAP_NUM(MAP_ROUTE1));
    CreateMon(&gPlayerParty[0],SPECIES_CLEFABLE,50,31,TRUE,123,OT_ID_PLAYER_ID,0);
    SetMonMoveSlot(&gPlayerParty[0],MOVE_DAZZLING_GLEAM,0);
    SetMonMoveSlot(&gPlayerParty[0],MOVE_GRASSY_TERRAIN,1);
    SetMonMoveSlot(&gPlayerParty[0],MOVE_TRICK_ROOM,2);
    SetMonMoveSlot(&gPlayerParty[0],MOVE_HEALING_WISH,3);
    CalculatePlayerPartyCount();
    CreateMon(&gEnemyParty[0],SPECIES_SNORLAX,50,31,TRUE,321,OT_ID_PLAYER_ID,0);
    CalculateEnemyPartyCount();
    gBattleTypeFlags=0;
    gMain.savedCallback=WildIdle;
    SetMainCallback2(CB2_InitBattle);
}
"""


def capture(exe, frames, menu):
    with tempfile.TemporaryDirectory() as tmp:
        snapshot = Path(tmp)/'battle.bmp'
        keys = Path(tmp)/'keys.txt'
        keys.write_text('450 454 1\n' + (f'{frames-80} {frames-76} 1\n' if menu=='moves' else ''))
        env = dict(os.environ, SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_TEST_FRAMES=str(frames),FIRERED_PC_TEST_FAST='1',
                   FIRERED_PC_SAVE_DIR=tmp,FIRERED_PC_SCREENSHOT=str(snapshot),
                   FIRERED_PC_TEST_INPUT=str(keys),DUALSCREEN_DEBUG='1')
        proc = subprocess.run([exe],env=env,cwd=tmp,timeout=60,capture_output=True)
        (exe.parent/(menu+'.log')).write_bytes(proc.stdout+proc.stderr)
        proc.check_returncode()
        with Image.open(snapshot) as shot:
            if shot.convert('RGB').getcolors(15) is not None:
                raise ValueError('Empty frame')
            shot.save(exe.parent/(menu+'.png'))


def verify_panels(folder, stage):
    # The default SDL test viewport centers a 240x160 image at 4x.
    # Verify white background and contrasting text in each menu cell.
    panels = []
    for menu in ('actions', 'moves'):
        with Image.open(folder/(menu+'.png')) as img:
            if img.size != (1280,720):
                raise ValueError(f'Unexpected SDL dimensions: {img.size}')
            panel = img.convert('RGB').crop((160,496,1120,670))
        panels.append(panel.tobytes())
        if stage == 'before':
            continue
        cells = ((540,740), (765,930)) if menu == 'actions' else ((62,338), (350,587), (665,935))
        for x0,x1 in cells:
            for y in (36,100):
                cell = panel.crop((x0,y,x1,y+48))
                count = cell.width * cell.height
                ratio = sum(n for n,color in cell.getcolors(count) if color==(255,255,255))/count
                if not 0.30 < ratio < 0.95:
                    raise ValueError(f'{menu}: missing or blank entry at {x0},{y}')
    if (panels[0]==panels[1]) != (stage=='before'):
        raise ValueError(f'Unexpected menu transition for {stage}')
    print('PASS',folder,stage)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux','windows'],required=True)
    parser.add_argument('--stage', choices=['before','after'],required=True)
    parser.add_argument('--frames',type=int,default=1500)
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--run',action='store_true')
    args=parser.parse_args()
    suffix='.exe' if args.platform=='windows' else ''
    folder=GAME/'output/native-wild'/args.stage/args.platform
    folder.mkdir(parents=True,exist_ok=True)
    exe=folder/('battle-probe'+suffix)
    if args.prepare:
        from test_native_dex import prepare, CACHE
        prepare(args.platform,exe,CACHE/('native-'+args.platform)/('pokemon-g-world'+suffix),BOOT,'WildBoot')
    if args.run:
        if hashlib.sha256(exe.read_bytes()).hexdigest() != json.loads(exe.with_suffix('.json').read_text())[1]:
            raise ValueError('Native probe changed')
        for menu in ('actions','moves'):
            capture(exe,args.frames,menu)
        verify_panels(folder,args.stage)
