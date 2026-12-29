"""Build in WSL with --prepare, run on target with --run.

Repeat both steps with --reserve after the standard --stage after test to
check invalid switching. Its return cursor is compared with normal B cancel.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops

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


def capture_party_detail(exe, start, reserve):
    """Only a party with a second slot can try to switch in the active mon."""
    events = [(start, 0x80), (start+20, 1), (start+180, 1), (start+230, 1)]
    name = 'already-active' if reserve else 'summary'
    capture(exe, start+360, name, events)
    events += [(start+400, 2), (start+550, 2)]
    if not reserve:
        events.append((start+680, 2))
    capture(exe, start+900, name+'-return', events)
    verify_detail(exe.parent, reserve)


def verify_detail(folder, reserve):
    name = 'already-active' if reserve else 'summary'
    with Image.open(folder / (name+'.png')) as shot:
        frame = shot.convert('RGB')
    if reserve:
        # The warning replaces the party footer with two lines of dark text.
        for y in (530, 594):
            line = frame.crop((185, y, 550, y+40))
            colors = line.getcolors(line.width * line.height)
            if not any(rgb == (98, 98, 98) and count > 500 for count, rgb in colors):
                raise ValueError('Missing line of the already-active warning')
    else:
        colors = frame.getcolors(frame.width * frame.height)
        if not any(rgb == (255, 246, 238) and count > 150000 for count, rgb in colors):
            raise ValueError('Summary not visible')
    base = folder.parent if reserve else folder
    with Image.open(base / 'party-return.png') as ref, Image.open(folder / (name+'-return.png')) as actual:
        diff = ImageChops.difference(ref.convert('RGB'), actual.convert('RGB'))
        if diff.crop((160,496,1120,670)).getbbox():
            raise ValueError(f'{name}: party cursor not restored')
    print('PASS', name, folder)


def capture_switch(exe, start):
    # Pokemon -> second slot -> Shift. Check entry before Snorlax can KO Pikachu.
    events = [(start, 0x80), (start+20, 1), (start+180, 0x80), (start+210, 1)]
    capture(exe, start+240, 'switch-select', events)
    capture(exe, start+760, 'switch-active', events+[(start+260, 1)])
    verify_switch(exe.parent)


def verify_switch(folder):
    with Image.open(folder / 'switch-active.png') as shot:
        # Yellow back sprite in the player's quadrant, outside party icons and HP bars.
        sprite = shot.convert('RGB').crop((160,270,620,490))
        colors = sprite.getcolors(sprite.width * sprite.height)
        if not any(rgb == (255, 238, 0) and count > 8000 for count, rgb in colors):
            raise ValueError('Reserve Pikachu did not enter the field')
    print('PASS switch to Pikachu', folder)


def capture(exe, frames, menu, events=()):
    with tempfile.TemporaryDirectory() as tmp:
        snapshot = Path(tmp)/'battle.bmp'
        keys = Path(tmp)/'keys.txt'
        sequence = [(450, 1), *events]
        # Replay button masks through the desktop mapper instead of injecting
        # already-translated GBA keys. Cover both Xbox cancel bindings.
        if os.name == 'nt':
            buttons = {1:0x1000, 2:0x2000 if menu.startswith('bag') else 0x4000,
                       16:8, 32:4, 64:1, 128:2}
            sequence = [(frame, buttons[key]) for frame,key in sequence]
        keys.write_text(''.join(f'{frame} {frame+4} {button:x}\n' for frame, button in sequence))
        env = dict(os.environ, SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_TEST_FRAMES=str(frames),FIRERED_PC_TEST_FAST='1',
                   FIRERED_PC_SAVE_DIR=tmp,FIRERED_PC_SCREENSHOT=str(snapshot),
                   FIRERED_PC_TEST_INPUT=str(keys),DUALSCREEN_DEBUG='1')
        if os.name == 'nt':
            env['FIRERED_PC_TEST_XINPUT'] = '1'
        proc = subprocess.run([exe],env=env,cwd=tmp,timeout=60,capture_output=True)
        (exe.parent/(menu+'.log')).write_bytes(proc.stdout+proc.stderr)
        proc.check_returncode()
        with Image.open(snapshot) as shot:
            if shot.convert('RGB').getcolors(15) is not None:
                raise ValueError('Empty frame')
            shot.save(exe.parent/(menu+'.png'))


def verify_submenus(folder):
    # Both runs start on Fight. After B, only the two cursor cells may change.
    bounds = (160, 496, 1120, 670)
    with Image.open(folder / 'actions.png') as shot:
        panel = shot.convert('RGB').crop(bounds)
    cursor = (516, 40, 540, 80)
    for menu, color, target in [
        ('bag', (255, 255, 205), (740, 40, 764, 80)),
        ('party', (57, 139, 139), (516, 104, 540, 144)),
    ]:
        with Image.open(folder / (menu + '.png')) as shot:
            # Check the item list background or striped team grid.
            colors = shot.convert('RGB').getcolors(shot.width * shot.height)
            if not any(rgb == color and count > 100000 for count, rgb in colors):
                raise ValueError(f'{menu}: submenu not visible')
        with Image.open(folder / (menu + '-return.png')) as shot:
            returned = shot.convert('RGB').crop(bounds)
        expected = panel.copy()
        expected.paste(panel.crop(target), cursor)
        expected.paste(panel.crop(cursor), target)
        if ImageChops.difference(expected, returned).getbbox():
            raise ValueError(f'{menu}: cancellation did not restore menu and cursor')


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
    parser.add_argument('--reserve',action='store_true',help='Test invalid and successful switching')
    parser.add_argument('--language', choices=['en','ptbr'], default='ptbr')
    args=parser.parse_args()
    if args.reserve and args.stage != 'after':
        parser.error('--reserve requires --stage after')
    suffix='.exe' if args.platform=='windows' else ''
    folder=GAME/('output/native-wild-en' if args.language == 'en' else 'output/native-wild')/args.stage/args.platform
    if args.reserve:
        folder = folder / 'reserve'
    folder.mkdir(parents=True,exist_ok=True)
    exe=folder/('battle-probe'+suffix)
    if args.prepare:
        from test_native_dex import prepare, CACHE
        boot = BOOT if args.language == 'ptbr' else BOOT.replace('GAME_LANGUAGE_PTBR', 'GAME_LANGUAGE_EN')
        if args.reserve:
            boot = boot.replace('CalculatePlayerPartyCount();',
                'CreateMon(&gPlayerParty[1],SPECIES_PIKACHU,45,31,TRUE,234,OT_ID_PLAYER_ID,0);\n'
                '    CalculatePlayerPartyCount();')
        prepare(args.platform,exe,CACHE/('native-'+args.platform)/('pokemon-g-world'+suffix),boot,'WildBoot')
    if args.run:
        if hashlib.sha256(exe.read_bytes()).hexdigest() != json.loads(exe.with_suffix('.json').read_text())[1]:
            raise ValueError('Native probe changed')
        if args.reserve:
            capture_party_detail(exe, args.frames, True)
            capture_switch(exe, args.frames)
            raise SystemExit
        capture(exe, args.frames, 'actions')
        capture(exe, args.frames, 'moves', [(args.frames-80, 1)])
        verify_panels(folder,args.stage)
        if args.stage == 'after':
            for menu, direction in [('bag', 0x10), ('party', 0x80)]:
                events = [(args.frames, direction), (args.frames+20, 1)]
                capture(exe, args.frames+180, menu, events)
                capture(exe, args.frames+360, menu+'-return', events+[(args.frames+200, 2)])
            verify_submenus(folder)
            print('PASS bag and party cancellation', folder)
            capture_party_detail(exe, args.frames, False)
