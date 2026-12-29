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
]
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
#include "pokemon.h"
extern char *getenv(const char *);
extern int atoi(const char *);
const u8 *gExpectedHint;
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
    switch(atoi(getenv("HINT_SCENE")))
    {
        SCENES
    }
    SetLastHealLocationWarp(HEAL_LOCATION_PALLET_TOWN);
    WarpIntoMap();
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
    GameSettings_SetLanguage(atoi(getenv("HINT_LANG")));
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
}
'''

CHECK = r'''
    {
        extern const u8 *gExpectedHint;
        extern int printf(const char *, ...);
        int i;
        printf("HintDialog %d ", str == gExpectedHint);
        for(i=0; i<512 && gStringVar4[i]!=EOS; i++) printf("%02x",gStringVar4[i]);
        printf("\n");
    }
'''


def prepare(platform, exe, game):
    src = CACHE / ('native-' + platform) / 'source'
    if digest(src.parent / game.name) != digest(game):
        raise ValueError('Mismatched cache')
    cases = []
    for i, (_, region, x, y, symbol, state) in enumerate(CASES):
        cases.append(f"""case {i}: {{
            extern const u8 {symbol}[];
            gExpectedHint = {symbol};
            SetWarpDestination(MAP_GROUP(MAP_{region}), MAP_NUM(MAP_{region}), -1, {x}, {y+1});
            VarSet(VAR_0x40CC, {state});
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


def capture(exe, i, lang, page=False):
    label = CASES[i][0] + '-' + ('ptbr' if lang else 'en')
    if page:
        label += '-page2'
    with tempfile.TemporaryDirectory() as tmp:
        keys = Path(tmp)/'keys.txt'
        keys.write_text('150 152 40\n175 178 1\n' + ('310 313 1\n' if page else ''))
        bmp = Path(tmp)/'frame.bmp'
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_TEST_FRAMES='450' if page else '300', FIRERED_PC_TEST_FAST='1',
                   FIRERED_PC_TEST_INPUT=str(keys), HINT_SCENE=str(i), HINT_LANG=str(lang),
                   FIRERED_PC_SAVE_DIR=tmp, FIRERED_PC_SCREENSHOT=str(bmp))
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
        if not page and 0xfb in result[0]:
            capture(exe, i, lang, True)
            if digest(exe.parent/(label+'.png')) == digest(exe.parent/(label+'-page2.png')):
                raise ValueError('Page did not advance: '+label)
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
