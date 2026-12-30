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
SCENE_SETUP = {
    'reporter': 'VarSet(VAR_HOENN_STORY, 19); VarSet(VAR_REGIONAL_REPORTS, 4);',
    'prize': 'VarSet(VAR_HOENN_STORY, 19); VarSet(VAR_REGIONAL_REPORTS, 4); VarSet(VAR_0x40CB, 5); VarSet(VAR_0x40E3, 4); VarSet(VAR_0x40D1, 3);',
}
SCENE_SETUP['replay'] = SCENE_SETUP['prize'] + ' VarSet(VAR_0x40D2, 1);'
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
    SCENE_SETUP[label] = setup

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
    SCENE_SETUP[label] = SCENE_SETUP['prize'] + ' ' + setup

CASES.append(('balls-full', 'HOENN_NEW_MAUVILLE_INSIDE', 13, 13, 'SeaSignal_NoSpaceMsg', 5))
SCENE_SETUP['balls-full'] = 'AddBagItem(ITEM_DIVE_BALL, 999);'
# The same upstairs travel desk is shared across Hoenn. Test the final
# stage before each change in advice and the final handoff to Goldenrod.
for index, progress in enumerate((3, 5, 9, 10, 14, 16, 17, 18, 19)):
    label = f'slateport-{progress}'
    symbol = 'DispatchNextMsg' if progress == 19 else f'DispatchTravel{index}Msg'
    CASES.append((label, 'HOENN_SLATEPORT_CITY_POKEMON_CENTER_2F', 12, 5, symbol, 0))
    SCENE_SETUP[label] = f'VarSet(VAR_HOENN_STORY, {progress});'

# Each TV broadcast uses an independent post-League save state.
for label, symbol, johto, hoenn, reports, aired in [
    ('ferry', 'PalletNews_Ferry', 0, 0, 0, 0),
    ('guides', 'PalletNews_Guides', 1, 0, 0, 0),
    ('studio', 'PalletNews_Studio', 0, 18, 0, 0),
    ('johto', 'PalletNews_JohtoLead', 0, 19, 0, 0),
    ('hoenn', 'PalletNews_HoennLead', 4, 0, 0, 0),
    ('coach', 'PalletNews_Coach', 4, 1, 0, 0),
    ('labs', 'PalletNews_Labs', 4, 19, 0, 0),
    ('birch', 'Homecoming_Text_NeedBirch', 4, 19, 1, 0),
    ('elm', 'Homecoming_Text_NeedElm', 4, 19, 2, 0),
    ('hall', 'PalletNews_Return', 4, 19, 3, 0),
    ('reporter', 'PalletNews_Reporter', 4, 19, 4, 0),
    ('light', 'PalletNews_Light', 4, 19, 4, 1),
    ('sailors', 'PalletNews_Sea', 4, 19, 5, 1),
]:
    label = 'tv-' + label
    CASES.append((label, 'PALLET_TOWN_PLAYERS_HOUSE_1F', 6, 1, symbol, 0))
    SCENE_SETUP[label] = (
        f'FlagSet(FLAG_SYS_GAME_CLEAR); VarSet(VAR_JOHTO_STORY, {johto}); '
        f'VarSet(VAR_HOENN_STORY, {hoenn}); VarSet(VAR_REGIONAL_REPORTS, {reports}); '
        f'VarSet(VAR_0x40D2, {aired});'
    )
# Early Pallet branches and late-game NPCs with mutually exclusive hints.
for label, variant, gender in [('boy', 'Boys', 0), ('girl', 'Girls', 1)]:
    CASES.append(('mom-' + label, 'PALLET_TOWN_PLAYERS_HOUSE_1F', 8, 4,
                  f'PalletTown_PlayersHouse_1F_Text_All{variant}LeaveOakLookingForYou', 0))
    SCENE_SETUP['mom-' + label] = (
        'FlagClear(FLAG_BEAT_RIVAL_IN_OAKS_LAB); '
        f'gSaveBlock2Ptr->playerGender = {gender};'
    )

for label, symbol, progress, bulletin in [
    ('keeper', 'Johto_OlivineCity_Lighthouse_1F_Text_Hint', 2, 0),
    ('listen', 'LightEcho_Text_Listen', 3, 1),
    ('upstairs', 'LightEcho_Text_Upstairs', 3, 2),
    ('report', 'LightEcho_Text_Report', 3, 4),
]:
    label = 'olivine-' + label
    CASES.append((label, 'JOHTO_OLIVINE_CITY_LIGHTHOUSE_1F', 3, 7, symbol, 0))
    SCENE_SETUP[label] = (
        f'VarSet(VAR_0x40F8, {progress}); VarSet(VAR_SLATEPORT_BULLETIN, 6); '
        f'VarSet(VAR_OLIVINE_BULLETIN, {bulletin});'
    )

CASES.extend([
    ('devon-lab', 'HOENN_RUSTBORO_CITY_HOUSE1', 7, 4, 'Hoenn_RustboroCity_House1_Text_Resident', 0),
    ('birch-port', 'HOENN_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB', 6, 4, 'BirchPort_Text_Hint', 0),
    ('bell', 'JOHTO_MT_SILVER_SNOW', 3, 12, 'SilverBellBeforeMsg', 0),
    ('bell-air', 'JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_6F', 10, 4, 'TrailStoryMsg', 0),
    ('bell-return', 'JOHTO_MT_SILVER_SNOW', 3, 12, 'SilverBellAfterMsg', 0),
    ('ship-early', 'HOENN_ABANDONED_SHIP_CAPTAINS_OFFICE', 6, 4, 'SeaSignal_EarlyMsg', 0),
    ('ship-log', 'HOENN_ABANDONED_SHIP_CAPTAINS_OFFICE', 6, 4, 'SeaSignal_WreckMsg', 1),
    ('wire', 'HOENN_TERRA_CAVE_END', 13, 11, 'SeaSignal_TerraMsg', 3),
    ('repair', 'HOENN_MARINE_CAVE_END', 16, 9, 'SeaSignal_MarineMsg', 4),
    ('repair-return', 'HOENN_MARINE_CAVE_END', 16, 9, 'SeaSignal_FiveMsg', 5),
    ('channel-clear', 'HOENN_NEW_MAUVILLE_INSIDE', 13, 13, 'SeaSignal_DoneMsg', 6),
])
SCENE_SETUP['birch-port'] = 'VarSet(VAR_HOENN_STORY, 6); FlagClear(FLAG_HIDE_HOENN_BIRCH_LAB_BIRCH);'
SCENE_SETUP['bell-air'] = 'VarSet(VAR_0x40D3, 1);'
SCENE_SETUP['bell-return'] = 'VarSet(VAR_0x40D3, 2);'

# Cianwood remedy, Olivine guide, rescue and lighthouse signal puzzle.
for progress, (label, symbol) in enumerate([
    ('herbs-tip', 'Johto_CianwoodCity_House2_Text_Tip'),
    ('herbs-mix', 'BeaconCare_Text_Mix'),
    ('herbs-carry', 'BeaconCare_Text_Carry'),
    ('herbs-thanks', 'BeaconCare_Text_Thanks'),
]):
    CASES.append((label, 'JOHTO_CIANWOOD_CITY_HOUSE2', 4, 4, symbol, 0))
    SCENE_SETUP[label] = f'VarSet(VAR_0x40F8, {progress});'

for label, symbol, progress, fog, bulletin in [
    ('ampharos-request', 'BeaconCare_Text_Request', 0, 0, 0),
    ('ampharos-light', 'BeaconCare_Text_Light', 2, 0, 0),
    ('ampharos-fog', 'BeaconFog_Text_Start', 3, 2, 0),
    ('ampharos-quiz', 'Johto_OlivineCity_Lighthouse_3F_Text_Question', 3, 0, 0),
    ('echo-short', 'LightEcho_Text_Retry', 3, 0, 2),
    ('echo-long', 'LightEcho_Text_Confirm', 3, 0, 2),
    ('echo-success', 'LightEcho_Text_Success', 3, 0, 2),
    ('echo-full', 'LightEcho_Text_Full', 3, 0, 3),
]:
    CASES.append((label, 'JOHTO_OLIVINE_CITY_LIGHTHOUSE_3F', 6, 5, symbol, 0))
    SCENE_SETUP[label] = (
        f'VarSet(VAR_0x40F8, {progress}); VarSet(VAR_0x40FC, {fog}); '
        f'VarSet(VAR_OLIVINE_BULLETIN, {bulletin});'
    )
SCENE_SETUP['echo-full'] += ' AddBagItem(ITEM_FULL_HEAL, 999);'
CASES.append(('echo-code', 'JOHTO_OLIVINE_CITY_LIGHTHOUSE_2F', 10, 6, 'LightEcho_Text_Code', 0))
SCENE_SETUP['echo-code'] = 'VarSet(VAR_OLIVINE_BULLETIN, 1);'

# A accepts the short pulse (wrong). B rejects it, then A accepts two short ones.
ANSWERS = {'echo-short': (1,), 'echo-long': (2,), 'echo-success': (2, 1)}

# Test directions from both ends of the rail and ferry services.
for label, town, x, y, suffix in (
    ('rail-gate', 'JOHTO_GOLDENROD_CITY_TRAIN_STATION', 7, 2, 'Platform'),
    ('rail-ferry', 'JOHTO_GOLDENROD_CITY_TRAIN_STATION', 9, 4, 'Ferry'),
    ('rail-league', 'ROUTE5_SOUTH_ENTRANCE', 5, 7, 'League'),
    ('rail-visit', 'ROUTE5_SOUTH_ENTRANCE', 5, 7, 'Visit'),
    ('rail-return', 'ROUTE5_SOUTH_ENTRANCE', 5, 7, 'Return'),
):
    CASES.append((label, town, x, y, 'Johto_GoldenrodCity_TrainStation_Text_' + suffix, 0))
SCENE_SETUP['rail-visit'] = 'FlagSet(FLAG_SYS_GAME_CLEAR);'
SCENE_SETUP['rail-return'] = 'FlagSet(FLAG_SYS_GAME_CLEAR); FlagSet(FLAG_WORLD_MAP_GOLDENROD_CITY);'

for step, (label, suffix) in enumerate((
    ('aqua-cabin', 'First'), ('aqua-passenger', 'Second'), ('aqua-captain', 'Third'),
    ('aqua-pearl', 'Thanks'), ('aqua-done', 'Epilogue'),
), start=1):
    CASES.append((label, 'JOHTO_OLIVINE_CITY_PORT_INSIDE', 5, 3, 'AquaPulse_' + suffix, 0))
    SCENE_SETUP[label] = f'VarSet(VAR_0x40CB, {step});'
CASES.append(('aqua-pier', 'JOHTO_SS_AQUA_1F_ROOM7', 4, 3, 'AquaPulse_1F_Room7', 0))

for prefix, city in (('lily', 'Lilycove'), ('slate', 'Slateport')):
    for state, suffix in (('closed', 'Closed'), ('boat', 'Board')):
        CASES.append((f'{prefix}-{state}', f'HOENN_{city.upper()}_CITY_HARBOR', 8, 10,
                      f'Hoenn_{city}City_Harbor_Text_{suffix}', 0))
    SCENE_SETUP[f'{prefix}-boat'] = 'FlagSet(FLAG_SYS_GAME_CLEAR);'
for label, symbol in (('faraway-clue', 'Faraway_Text_Clue'), ('faraway-copy', 'Faraway_Recall'),
                      ('faraway-map', 'Faraway_Text_Sail')):
    CASES.append((label, 'HOENN_SLATEPORT_CITY_HARBOR', 16, 11, symbol, 0))
SCENE_SETUP['faraway-copy'] = 'FlagSet(FLAG_SYS_GAME_CLEAR); VarSet(VAR_0x406D, 1);'
SCENE_SETUP['faraway-map'] = SCENE_SETUP['faraway-copy'] + ' AddBagItem(ITEM_OLD_SEA_MAP, 1);'

CASES.append(('union-rfu', 'VIRIDIAN_CITY_POKEMON_CENTER_2F', 6, 3,
              'CableClub_Text_UnionRoomAdapterNotConnected', 0))
SCENE_SETUP['union-rfu'] = 'FlagSet(FLAG_SYS_POKEDEX_GET);'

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
            {SCENE_SETUP.get(label, '')}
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
REVISITS = {'high': 3, 'low': 3, 'prize': 5, 'reporter': 2, 'ecruteak': 2, 'listener': 2, 'full': 2, 'balls-full': 2, 'union-rfu': 4}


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
        actions = ANSWERS.get(scene, ()) + (1,) * presses
        keys.write_text('150 152 40\n175 178 1\n' + ''.join(
            f'{t} {t+3} {button:x}\n' for t, button in zip(range(310,310+len(actions)*115,115), actions)))
        bmp = Path(tmp)/'frame.bmp'
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                   FIRERED_PC_TEST_FRAMES=str(300+len(actions)*115), FIRERED_PC_TEST_FAST='1',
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


def run(exe, game, selected=None):
    if json.loads(exe.with_suffix('.json').read_text()) != [digest(game), digest(exe)]:
        raise ValueError('Native build changed')
    # Exercise the newest branches first, including on short targeted runs.
    scenes = [(i, case) for i, case in reversed(list(enumerate(CASES))) if not selected or case[0] in selected]
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {(i, lang): pool.submit(capture, exe, i, lang) for i, _ in scenes for lang in (0, 1)}
    for i, scene in scenes:
        rows = [jobs[i, lang].result() for lang in (0, 1)]
        if rows[0] == rows[1]:
            raise ValueError(scene[0])
        print('PASS',scene[0])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform',choices=['linux','windows'],required=True)
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--out', type=Path, default=GAME/'output/native-hints')
    parser.add_argument('--scenes', nargs='+', choices=[case[0] for case in CASES])
    parser.add_argument('--run',action='store_true')
    args = parser.parse_args()
    folder = args.out.resolve()/args.platform
    folder.mkdir(exist_ok=True,parents=True)
    suffix = '.exe' if args.platform == 'windows' else ''
    probe = folder/('hints'+suffix)
    binary = GAME/'output/pc'/args.platform/('pokemon-g-world'+suffix)
    if args.prepare:
        prepare(args.platform,probe,binary)
    if args.run:
        run(probe,binary,args.scenes)
