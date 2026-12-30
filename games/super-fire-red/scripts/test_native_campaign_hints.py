"""Drive map NPCs after seeding isolated story states. Run --prepare on Linux."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image
from test_dewford_journey import CACHE
from test_native_encounters import compile_probe, digest, GAME

CASES = [
    ('pallet-rest', 'PALLET_TOWN_PLAYERS_HOUSE_1F', 8, 4, 'PalletTown_PlayersHouse_1F_Text_YouShouldTakeQuickRest', 0),
    ('ecruteak', 'JOHTO_ECRUTEAK_CITY_BATTLE_TOWER_LOBBY', 9, 6, 'DispatchJohtoFinalMsg', 0),
    ('listener', 'HOENN_NEW_MAUVILLE_INSIDE', 13, 13, 'SeaSignal_TwoMsg', 2),
    ('high', 'HOENN_SHOAL_CAVE_HIGH_TIDE_INNER_ROOM', 12, 6, 'SeaSignal_ShoalMsg', 2),
    ('low', 'HOENN_SHOAL_CAVE_LOW_TIDE_ICE_ROOM', 12, 10, 'SeaSignal_ShoalMsg', 2),
    ('high-return', 'HOENN_SHOAL_CAVE_HIGH_TIDE_INNER_ROOM', 12, 6, 'SeaSignal_ThreeMsg', 3),
    ('low-return', 'HOENN_SHOAL_CAVE_LOW_TIDE_ICE_ROOM', 12, 10, 'SeaSignal_ThreeMsg', 3),
    ('reporter', 'JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_6F', 10, 4, 'DispatchDesk3Msg', 0),
    ('prize', 'JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_6F', 10, 4, 'DispatchPrize', 6),
    ('replay', 'JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_6F', 10, 4, 'DispatchReplayMsg', 6),
    ('engineer-return', 'HOENN_NEW_MAUVILLE_INSIDE', 13, 13, 'SeaSignal_ThreeMsg', 3),
]
REPORTER_SETUP = {
    'reporter': 'VarSet(VAR_HOENN_STORY, 19); VarSet(VAR_REGIONAL_REPORTS, 4);',
    'prize': 'VarSet(VAR_HOENN_STORY, 19); VarSet(VAR_REGIONAL_REPORTS, 4); VarSet(VAR_0x40CB, 5); VarSet(VAR_0x40E3, 4); VarSet(VAR_0x40D1, 3);',
}
REPORTER_SETUP['replay'] = REPORTER_SETUP['prize'] + ' VarSet(VAR_0x40D2, 1);'
# Seed the last unmet prerequisite. The actual map scripts select the message.
BLOCKERS = {
    'elm': ('DispatchJohto0Msg', 'VarSet(VAR_JOHTO_STORY, 2);'),
    'basement': ('DispatchJohto1Msg', 'VarSet(VAR_0x402D, 0);'),
    'frequency': ('ElmTech_Text_Hint', 'VarSet(VAR_0x402D, 1);'),
    'dj': ('ElmRadio_Text_Hint', 'VarSet(VAR_0x402D, 2);'),
    'scout': ('DispatchJohtoScoutMsg', 'FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));'),
    'admin': ('DispatchJohtoAdminMsg', 'FlagClear(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));'),
    'medicine': ('DispatchJohto2Msg', 'VarSet(VAR_0x40F8, 2);'),
    'relay': ('DispatchJohto3Msg', 'VarSet(VAR_0x40FD, 2);'),
    'badges': ('DispatchJohto4Msg', 'VarSet(VAR_JOHTO_STORY, 3);'),
}
for label, (symbol, setup) in BLOCKERS.items():
    CASES.append((label, 'JOHTO_ECRUTEAK_CITY_BATTLE_TOWER_LOBBY', 9, 6, symbol, 0))
    REPORTER_SETUP[label] = setup

for label, symbol, state, setup in [
    ('silver', 'DispatchDesk0Msg', 0, 'VarSet(VAR_JOHTO_STORY, 3);'),
    ('league', 'DispatchDesk1Msg', 0, 'VarSet(VAR_HOENN_STORY, 18);'),
    ('reports', 'DispatchDesk2Msg', 0, 'VarSet(VAR_REGIONAL_REPORTS, 3);'),
    ('ash', 'DispatchDesk4Msg', 0, 'VarSet(VAR_0x40E3, 3);'),
    ('signal', 'DispatchDesk5Msg', 5, ''),
    ('dive', 'DispatchDesk6Msg', 6, 'VarSet(VAR_0x40D1, 2);'),
    ('full', 'DispatchFullMsg', 6, 'AddBagItem(ITEM_RARE_CANDY, 999);'),
]:
    CASES.append((label, 'JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_6F', 10, 4, symbol, state))
    REPORTER_SETUP[label] = REPORTER_SETUP['prize'] + ' ' + setup

CASES.append(('balls-full', 'HOENN_NEW_MAUVILLE_INSIDE', 13, 13, 'SeaSignal_NoSpaceMsg', 5))
REPORTER_SETUP['balls-full'] = 'AddBagItem(ITEM_DIVE_BALL, 999);'
BOOT = r'''
#include "overworld.h"
#include "load_save.h"
#include "string_util.h"
#include "game_settings.h"
#include "constants/maps.h"
#include "constants/heal_locations.h"
#include "constants/opponents.h"
#include "event_data.h"
#include "battle_setup.h"
#include "item.h"
#include "constants/items.h"
#include "pokemon.h"
extern char *getenv(const char *);
extern int atoi(const char *);
const u8 *gExpectedHint;
void HintLogState(void)
{
    extern int printf(const char *, ...);
    extern const u8 DispatchFullMsg[], DispatchPrize[], SeaSignal_NoSpaceMsg[], SeaSignal_RewardMsg[];
    u16 item = (gExpectedHint == SeaSignal_NoSpaceMsg || gExpectedHint == SeaSignal_RewardMsg)
        ? ITEM_DIVE_BALL : ITEM_RARE_CANDY;
    printf("HintState %u %u %u\n", VarGet(VAR_0x40CC), VarGet(VAR_0x40D2), BagGetQuantityByItemId(item));
    // In retry fixtures only, simulate freeing exactly one reward's worth of
    // space after the game has already refused the first payment.
    if (getenv("HINT_FREE_SPACE") && BagGetQuantityByItemId(item) == 999)
    {
        if (gExpectedHint == DispatchFullMsg)
        {
            RemoveBagItem(item, 3);
            gExpectedHint = DispatchPrize;
        }
        else if (gExpectedHint == SeaSignal_NoSpaceMsg)
        {
            RemoveBagItem(item, 5);
            gExpectedHint = SeaSignal_RewardMsg;
        }
    }
}
static void HintBoot(void)
{
    static const u8 name[] = _("WWWWWWW");
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    SetMainCallback2(CB2_NewGame);
}
void HintSetup(void)
{
    CreateMon(&gPlayerParty[0], SPECIES_BULBASAUR, 5, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    CalculatePlayerPartyCount();
    FlagSet(FLAG_SYS_POKEMON_GET);
    FlagSet(FLAG_BEAT_RIVAL_IN_OAKS_LAB);
    VarSet(VAR_JOHTO_STORY, 4);
    VarSet(VAR_0x402D, 3);
    VarSet(VAR_0x40F8, 3);
    VarSet(VAR_0x40FD, 3);
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_SCOUT));
    FlagSet(GetTrainerFlagId(TRAINER_JOHTO_ROCKET_ADMIN));
    switch(atoi(getenv("HINT_SCENE")))
    {
        SCENES
    }
    SetLastHealLocationWarp(HEAL_LOCATION_PALLET_TOWN);
    WarpIntoMap();
    GameSettings_SetLanguage(atoi(getenv("HINT_LANG")));
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
}
'''

CHECK = r'''
    {
        extern const u8 *gExpectedHint;
        extern int printf(const char *, ...);
        extern void HintLogState(void);
        int i;
        printf("HintDialog %d ", str == gExpectedHint);
        for(i=0; i<512 && gStringVar4[i]!=EOS; i++) printf("%02x",gStringVar4[i]);
        printf("\n");
        HintLogState();
    }
'''


def prepare(platform, exe, game):
    src = CACHE / ('native-' + platform) / 'source'
    if digest(src.parent / game.name) != digest(game):
        raise ValueError('Mismatched cache')
    cases = []
    for i, (label, region, x, y, symbol, state) in enumerate(CASES):
        cases.append(f"""case {i}: {{
            extern const u8 {symbol}[];
            gExpectedHint = {symbol};
            SetWarpDestination(MAP_GROUP(MAP_{region}), MAP_NUM(MAP_{region}), -1, {x}, {y+1});
            VarSet(VAR_0x40CC, {state});
            {REPORTER_SETUP.get(label, '')}
            break;
        }}""")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'src').mkdir()
        for filename, marker, change in [
            ('main', 'static void InitMainCallbacks(void)\n{', BOOT.replace('SCENES','\n'.join(cases))),
            ('overworld', '    ResetInitialPlayerAvatarState();', '    {extern void HintSetup(void); HintSetup();}\n'),
            ('field_message_box', '    StringExpandPlaceholders(gStringVar4, str);', CHECK)]:
            code = (src/f'src/{filename}.c').read_text()
            if filename == 'field_message_box':
                change = marker + CHECK
            elif filename == 'overworld':
                marker = '    NewGameInitData();\n' + marker
                change = '    NewGameInitData();\n' + change + '    ResetInitialPlayerAvatarState();'
            else:
                change += marker
            if code.count(marker) != 1:
                raise ValueError((filename, code.count(marker)))
            code = code.replace(marker, change)
            code = code.replace('SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);','SetMainCallback2(HintBoot);')
            (work/f'src/{filename}.c').write_text(code)
        compile_probe(work, exe, platform, src, encounters=False)
    exe.with_suffix('.json').write_text(json.dumps([digest(game), digest(exe)]))


# Consecutive interactions in one process. Each press closes a page or reopens
# the conversation after release. Values are counts before the final capture.
REVISITS = {'high': 3, 'low': 3, 'prize': 5, 'reporter': 2, 'ecruteak': 2, 'listener': 2, 'full': 2, 'balls-full': 2}


def capture(exe, i, lang, page=1, revisit=False):
    label = CASES[i][0] + '-' + ('ptbr' if lang else 'en')
    scene = CASES[i][0]
    if revisit:
        label += '-again'
    elif page > 1:
        label += f'-page{page}'
    with tempfile.TemporaryDirectory() as tmp:
        keys = Path(tmp)/'keys.txt'
        presses = REVISITS[scene] if revisit else page-1
        if revisit and lang and scene in ('ecruteak','listener'):
            presses += 1
        keys.write_text('150 152 40\n175 178 1\n' + ''.join(
            f'{t} {t+3} 1\n' for t in range(310,310+presses*115,115)))
        bmp = Path(tmp)/'frame.bmp'
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_TEST_FRAMES=str(300+presses*115), FIRERED_PC_TEST_FAST='1',
                   FIRERED_PC_TEST_INPUT=str(keys), HINT_SCENE=str(i), HINT_LANG=str(lang),
                   FIRERED_PC_SAVE_DIR=tmp, FIRERED_PC_SCREENSHOT=str(bmp))
        if revisit and scene in ('full', 'balls-full'):
            env['HINT_FREE_SPACE'] = '1'
        p = subprocess.run([exe], env=env, cwd=tmp, timeout=60, capture_output=True, check=True)
        with Image.open(bmp) as image:
            if image.convert('RGB').getcolors(15) is not None:
                raise ValueError('Empty frame '+label)
            image.save(exe.parent/(label+'.png'))
        lines = [s for s in p.stdout.decode(errors='replace').splitlines() if 'HintDialog' in s]
        result = [bytes.fromhex(line.split('HintDialog 1 ')[1]) for line in lines if 'HintDialog 1 ' in line]
        if not result:
            raise ValueError('Expected NPC message not triggered: '+label)
        if i == 0 and bytes([0xd1]) * 7 not in result[0]:
            raise ValueError('Player placeholder did not expand: '+label)
        if revisit:
            states = [line.split('HintState ')[1] for line in p.stdout.decode(errors='replace').splitlines()
                      if 'HintState ' in line]
            print(label,states,flush=True)
            if scene in ('high', 'low'):
                if states != ['2 0 0', '3 0 0', '3 0 0'] or lines[-2] != lines[-1]:
                    raise ValueError('Shoal hint did not persist: '+label)
            elif scene in ('full', 'balls-full'):
                expected = ['6 0 999', '6 1 999'] if scene == 'full' else ['5 0 999', '5 0 994']
                if states != expected or len(result) != 2 or result[0] == result[1]:
                    raise ValueError('Reward retry did not reach the expected dialogue: '+label)
            elif scene == 'prize':
                if states != ['6 1 3'] * 3 or lines[-2] != lines[-1]:
                    raise ValueError('Unexpected reward replay: '+label)
            elif len(result) != 2 or result[0] != result[1]:
                raise ValueError('Missing or inconsistent repeat: '+label)
        elif page == 1:
            # Both scroll (0xfa) and new paragraph (0xfb) wait for input.
            waits = result[0].count(0xfa) + result[0].count(0xfb)
            for n in range(2, waits+2):
                capture(exe, i, lang, n)
                if digest(exe.parent/(label+'.png')) == digest(exe.parent/(label+f'-page{n}.png')):
                    raise ValueError('Page did not advance: '+label)
            if scene in REVISITS:
                capture(exe, i, lang, revisit=True)
        return result[0]


def run(exe, game):
    if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
        raise ValueError('Native build changed')
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {(i, lang): pool.submit(capture, exe, i, lang) for i in range(len(CASES)) for lang in (0, 1)}
    for i, scene in enumerate(CASES):
        rows = [jobs[i, lang].result() for lang in (0, 1)]
        if rows[0] == rows[1]:
            raise ValueError(scene[0])
        print('PASS',scene[0])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform',choices=['linux','windows'],required=True)
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--run',action='store_true')
    args = parser.parse_args()
    folder = GAME/'output/native-hints'/args.platform
    folder.mkdir(exist_ok=True,parents=True)
    suffix = '.exe' if args.platform == 'windows' else ''
    probe = folder/('hints'+suffix)
    binary = GAME/'output/pc'/args.platform/('pokemon-g-world'+suffix)
    if args.prepare:
        prepare(args.platform,probe,binary)
    if args.run:
        run(probe,binary)
