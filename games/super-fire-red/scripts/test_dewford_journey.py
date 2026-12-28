"""Run a single continuous coastal journey through the real GBA loader and mGBA.

Run on Linux with the region build dependencies and cached agbcc. The game
checkout is read-only. Only the initial New Game location uses a test warp.
"""
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile

from dewford_path import dewford_path

GAME = Path(__file__).resolve().parents[1]
ACTIVE = os.environ.get('DEWFORD_ACTIVE') == '1'
OUT = GAME / 'output/tests' / ('dewford-active' if ACTIVE else 'dewford-journey')
CACHE = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'firered-386'


def plan():
    layouts = {entry['id']: entry for entry in json.loads(
        (GAME / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in entry}
    data = GAME / 'src/data/tilesets'
    tables = {name: [v for v, in struct.iter_unpack('<I', (GAME / path).read_bytes())]
              for name, path in re.findall(r'const u32 (\w+)\[\] = INCBIN_U32\("([^"]+)"\)',
                                           (data / 'metatiles.h').read_text())}
    tilesets = {name: tables[re.search(r'\.metatileAttributes = (\w+)', body)[1]]
                for name, body in re.findall(r'const struct Tileset (\w+) =\s*\{(.*?)\};',
                                             (data / 'headers.h').read_text(), re.S)}
    steps = dewford_path(GAME, layouts, tilesets, centers=True, active=ACTIVE)
    assert next(s for s in steps if s[1] == "SURF") == ('UP', 'SURF', 'MAP_HOENN_DEWFORD_TOWN', 19, 9, 1)
    assert [s[2] for s in steps if s[1] == 'MAP'] == [
        'MAP_HOENN_ROUTE107', 'MAP_HOENN_ROUTE108', 'MAP_HOENN_ROUTE109', 'MAP_HOENN_SLATEPORT_CITY']
    assert steps[-1][2:] == ('MAP_HOENN_SLATEPORT_CITY', 19, 20, 0)
    assert sum(s[1] == 'SURF' for s in steps) == 1
    assert sum(s[5] != t[5] for s, t in zip(steps, steps[1:])) == 2
    # Slateport's Center has already been visited and exited. Retrace the
    # outdoor path in the same session, acquiring Surf again on Route 109.
    outward = steps[:-2]
    assert all(step[1] == 'DOOR' for step in steps[-2:])
    previous = [('NONE', 'POS', 'MAP_HOENN_DEWFORD_TOWN', 2, 11, 0)] + outward[:-1]
    opposite = {'UP': 'DOWN', 'DOWN': 'UP', 'LEFT': 'RIGHT', 'RIGHT': 'LEFT'}
    for current, target in reversed(list(zip(outward, previous))):
        mode = 'MAP' if current[2] != target[2] else 'SURF' if target[5] and not current[5] else 'POS'
        steps.append((opposite[current[0]], mode, *target[2:]))
    assert steps[-1][2:] == ('MAP_HOENN_DEWFORD_TOWN', 2, 11, 0)
    assert [s[2] for s in steps[len(outward)+2:] if s[1] == 'MAP'] == [
        'MAP_HOENN_ROUTE109', 'MAP_HOENN_ROUTE108', 'MAP_HOENN_ROUTE107', 'MAP_HOENN_DEWFORD_TOWN']
    assert sum(s[1] == 'SURF' for s in steps) == 2
    assert sum(s[5] != t[5] for s, t in zip(steps, steps[1:])) == 4
    return steps


HOOK = r"""
#include "overworld.h"
#include "fieldmap.h"
#include "palette.h"
#include "script.h"
#include "field_player_avatar.h"
#include "constants/maps.h"
#include "string_util.h"
#include "battle.h"
#include "battle_controllers.h"
#include "pokemon.h"
void CB2_NewGame(void);
void CB1_Overworld(void);
EWRAM_DATA volatile u32 gPilotCase = 0, gPilotStage = 0, gPilotShot = 0;
EWRAM_DATA volatile u16 gPilotKeys = 0;
EWRAM_DATA u8 gPilotResult[128] = {0};
EWRAM_DATA static u16 sCoastIndex = 0, sCoastFrames = 0, sCoastIdle = 0;
struct CoastStep { u16 keys; u8 group, map, x, y, surfing, shot; };
static const struct CoastStep sCoastSteps[] = {
    COAST_STEPS
};
static void CoastBoot(void)
{
    static const u8 name[] = _("TEST");
    if (!gPilotCase) return;
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    gPilotStage = 1;
    SetMainCallback2(CB2_NewGame);
}
void CoastTick(void)
{
    const struct CoastStep *step;
    s16 x, y;
    bool8 field, surf, arrived;
    u8 group, map;
    if (gPilotStage != 1) return;
#ifdef COAST_ACTIVE
    if (gMain.inBattle)
    {
        u16 species = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES);
        if (!gPilotResult[13])
        {
            gPilotResult[13] = 1;
            gPilotResult[8]++;
            if (gBattleTypeFlags & BATTLE_TYPE_TRAINER)
                gPilotResult[10]++;
            else
                gPilotResult[11]++;
            gPilotResult[14] = (gBattleTypeFlags & BATTLE_TYPE_TRAINER) ? gTrainerBattleOpponent_A : 0;
            gPilotResult[15] = (gBattleTypeFlags & BATTLE_TYPE_TRAINER) ? gTrainerBattleOpponent_A >> 8 : 0;
            sCoastFrames = 0;
        }
        gPilotResult[16] = species;
        gPilotResult[17] = species >> 8;
        gPilotKeys = (++sCoastFrames % 8) < 3 ? A_BUTTON : 0;
        if (gPilotKeys && gBattleBufferA[0][0] == CONTROLLER_CHOOSEMOVE
            && gMoveSelectionCursor[0] == 0 && gBattleMons[0].pp[0] == 0)
            gPilotKeys = DPAD_RIGHT;
        if (sCoastFrames > 26000)
        {
            gPilotResult[7] = 2;
            gPilotShot = 100;
            gPilotStage = 3;
        }
        return;
    }
    if (gPilotResult[13])
    {
        gPilotResult[12] = gBattleOutcome;
        gPilotResult[13] = 0;
        gPilotKeys = 0;
        if (gBattleOutcome != B_OUTCOME_WON)
        {
            gPilotResult[7] = 3;
            gPilotStage = 3;
            return;
        }
        gPilotResult[9]++;
        sCoastIdle = sCoastFrames = 0;
    }
#endif
    if (gMain.callback1 != CB1_Overworld) return;
    step = &sCoastSteps[sCoastIndex];
    PlayerGetDestCoords(&x, &y);
    x -= MAP_OFFSET;
    y -= MAP_OFFSET;
    group = gSaveBlock1Ptr->location.mapGroup;
    map = gSaveBlock1Ptr->location.mapNum;
    field = !ArePlayerFieldControlsLocked() && !gPaletteFade.active;
    surf = TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING) != 0;
    arrived = group == step->group && map == step->map && x == step->x && y == step->y;
    sCoastFrames++;
    gPilotKeys = 0;
    gPilotResult[0] = sCoastIndex;
    gPilotResult[1] = sCoastIndex >> 8;
    gPilotResult[2] = group;
    gPilotResult[3] = map;
    gPilotResult[4] = x;
    gPilotResult[5] = y;
    gPilotResult[6] = surf;
    if (sCoastFrames > 1800)
    {
        gPilotResult[7] = 1;
        gPilotShot = 100;
        gPilotStage = 3;
        return;
    }
    if (arrived && field && surf == step->surfing)
    {
        if (++sCoastIdle < 30) return;
        if (step->shot) gPilotShot = step->shot;
        sCoastIdle = 0;
        sCoastFrames = 0;
        if (++sCoastIndex == ARRAY_COUNT(sCoastSteps))
        {
            gPilotResult[0] = sCoastIndex;
            gPilotResult[1] = sCoastIndex >> 8;
            gPilotStage = 3;
        }
        return;
    }
    sCoastIdle = 0;
    if (step->surfing && !surf)
        gPilotKeys = sCoastFrames < 16 ? step->keys : ((sCoastFrames & 15) == 0 ? A_BUTTON : 0);
    else if (field && !arrived)
        gPilotKeys = step->keys;
#ifdef COAST_ACTIVE
    else if (!field && !gPaletteFade.active)
        gPilotKeys = (sCoastFrames % 8) < 3 ? A_BUTTON : 0;
#endif
}
"""

SETUP = r"""
#include "pokemon.h"
#include "constants/heal_locations.h"
#include "event_data.h"
#include "constants/moves.h"
#include "constants/opponents.h"
#include "constants/items.h"
#include "elite_four.h"
u16 GetTrainerFlagId(u16 trainerId);
void CoastSetup(void)
{
    u16 move = MOVE_SURF;
    SetWarpDestination(MAP_GROUP(COAST_ORIGIN), MAP_NUM(COAST_ORIGIN), -1, COAST_X, COAST_Y);
    SetLastHealLocationWarp(HEAL_LOCATION_PALLET_TOWN);
    WarpIntoMap();
    CreateMon(&gPlayerParty[0], SPECIES_BLASTOISE, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    CalculatePlayerPartyCount();
    SetMonData(&gPlayerParty[0], MON_DATA_MOVE1, &move);
    FlagSet(FLAG_BADGE05_GET);
    FlagSet(FLAG_SYS_POKEMON_GET);
#ifdef COAST_ACTIVE
    {
        u8 pp = 32, bonus = 3;
        u16 item = ITEM_LEPPA_BERRY;
        gPlayerParty[1] = gPlayerParty[0];
        CreateMon(&gPlayerParty[0], SPECIES_MEWTWO, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
        move = MOVE_SWIFT;
        SetMonData(&gPlayerParty[0], MON_DATA_MOVE1, &move);
        SetMonData(&gPlayerParty[0], MON_DATA_PP_BONUSES, &bonus);
        SetMonData(&gPlayerParty[0], MON_DATA_PP1, &pp);
        move = MOVE_CONFUSION;
        pp = 25;
        SetMonData(&gPlayerParty[0], MON_DATA_MOVE2, &move);
        SetMonData(&gPlayerParty[0], MON_DATA_PP2, &pp);
        SetMonData(&gPlayerParty[0], MON_DATA_HELD_ITEM, &item);
        EliteFour_ApplyFacilityTraining(&gPlayerParty[0]);
        CalculatePlayerPartyCount();
        gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SET;
        gSaveBlock2Ptr->optionsBattleSceneOff = TRUE;
        gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;
    }
#else
    {
        u16 trainer;
        VarSet(VAR_REPEL_STEP_COUNT, 60000);
        for (trainer = TRAINER_HOENN_CALVIN; trainer < NUM_TRAINERS; trainer++)
            FlagSet(GetTrainerFlagId(trainer));
        EXTRA_FLAGS
    }
#endif
}
"""


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Expected one source anchor: {old}')
    return source.replace(old, new)


def instrument(build, steps, origin=('MAP_HOENN_DEWFORD_TOWN', 2, 11), source=GAME):
    location, x, y = origin
    rows = [f'{{0, MAP_GROUP({location}), MAP_NUM({location}), {x}, {y}, 0, 1}}']
    shots = [0]
    for i, (key, mode, location, x, y, surf) in enumerate(steps, 1):
        shot = 0
        if mode in ('MAP', 'SURF', 'DOOR') or (i > 1 and steps[i - 2][5] != surf) or i == len(steps):
            shots.append(i)
            shot = len(shots)
        rows.append(f'{{DPAD_{key}, MAP_GROUP({location}), MAP_NUM({location}), {x}, {y}, {surf}, {shot}}}')
    main = (source / 'src/main.c').read_text()
    anchor = 'static void InitMainCallbacks(void)\n{'
    main = replace_once(main, anchor, HOOK.replace('COAST_STEPS', ',\n    '.join(rows)) + '\n' + anchor)
    main = replace_once(main, 'SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);', 'SetMainCallback2(CoastBoot);')
    main = replace_once(main, '    ReadKeys();', '    CoastTick();\n    ReadKeys();')
    main = main.replace('#include "global.h"', '#include "global.h"\nvoid CoastTick(void);', 1)
    define = '#define COAST_ACTIVE\n' if ACTIVE else ''
    (build / 'src/main.c').write_text(define + main)
    world = (source / 'src/overworld.c').read_text()
    anchor = '    NewGameInitData();\n    ResetInitialPlayerAvatarState();'
    world = replace_once(world, anchor, '    NewGameInitData();\n    CoastSetup();\n    ResetInitialPlayerAvatarState();')
    world = world.replace('#include "global.h"', '#include "global.h"\nvoid CoastSetup(void);', 1)
    trainers = json.loads((GAME / 'hack-data/region_pilot_trainers.json').read_text())['trainers']
    flags = '\n    '.join(f'FlagSet(GetTrainerFlagId({name}));' for name, entry in trainers.items() if entry.get('slot'))
    setup = SETUP.replace('COAST_ORIGIN', origin[0]).replace('COAST_X', str(origin[1])).replace('COAST_Y', str(origin[2]))
    (build / 'src/overworld.c').write_text(define + world + setup.replace('EXTRA_FLAGS', flags))
    return shots


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = OUT / 'results.json'
    report.write_text('{"status":"running"}\n')
    steps = plan()
    build = Path(tempfile.mkdtemp(prefix='dewford-journey-', dir=CACHE))
    (OUT / 'build-path.txt').write_text(str(build) + '\n')
    print(f'Building in {build} for {len(steps)} inputs', flush=True)
    excluded = {'output', 'hack-data', 'native', 'scripts', 'patches', 'hack.mk', '.git'}
    def ignored(folder, names):
        if Path(folder) == GAME:
            return excluded
        if Path(folder) == GAME / 'tools':
            return {'agbcc'}
        return set()
    shutil.copytree(GAME, build, ignore=ignored, dirs_exist_ok=True)
    subprocess.run(['bash', 'install.sh', str(build)], cwd=CACHE / 'agbcc', check=True, stdout=subprocess.DEVNULL)
    shots = instrument(build, steps)
    with (OUT / 'build.log').open('w') as log:
        subprocess.run(['make', '-j4'], cwd=build, stdout=log, stderr=subprocess.STDOUT, check=True)
    run(build, steps, shots, report)


def run(build, steps, shots, report, *, expected_shots=16, route='Dewford to Slateport and back'):
    symbols = {parts[2]: parts[0] for line in subprocess.check_output(
        ['arm-none-eabi-nm', 'pokefirered.elf'], cwd=build, text=True).splitlines()
        if len(parts := line.split()) == 3}
    runner = build / 'region-pilot-smoke'
    subprocess.run(['gcc', '-DCHECK_HOENN_WATER', '-O2', '-Wall', '-Wextra', str(GAME / 'scripts/region_pilot_smoke.c'),
                    '-o', str(runner), '-lmgba', '-lpng'], check=True)
    command = [str(runner), str(build / 'pokefirered.gba'), str(OUT / 'coast'), '1',
               *['0x' + symbols[s] for s in ('gPilotCase', 'gPilotStage', 'gPilotResult', 'gPilotKeys', 'gPilotShot')]]
    for old in OUT.glob('coast-case1-*.png'):
        old.unlink()
    with (OUT / 'emulator.log').open('w') as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=300, check=True)
    result = re.search(r'case=1 stage=3 text=([0-9a-f]+)', (OUT / 'emulator.log').read_text())
    if not result:
        raise RuntimeError('No final emulator record')
    row = bytes.fromhex(result[1])
    done = int.from_bytes(row[:2], 'little')
    if row[7] or done != len(steps) + 1:
        report.write_text(json.dumps({'status': 'failed', 'step': done, 'observed': list(row[2:7]),
                                      'expected': steps[done - 1] if 0 < done <= len(steps) else None},
                                     indent=2) + '\n')
        raise RuntimeError(f'At step {done}: map, xy, surf={list(row[2:7])}, expected {steps[done-1] if done else "start"}')
    screenshots = [OUT / f'coast-case1-step{i}.png' for i in range(len(shots))]
    if len(shots) != expected_shots or any(not p.is_file() or not p.stat().st_size for p in screenshots):
        raise RuntimeError(f'Missing coastal screenshots for checkpoints {shots}')
    battles = dict(started=row[8], won=row[9], trainers=row[10], wild=row[11])
    if ACTIVE and any(not (OUT / f'coast-case1-battle{i}.png').is_file() for i in range(row[8])):
        raise RuntimeError(f'Missing battle screenshots: {battles}')
    if ACTIVE and (not row[10] or not row[11] or row[8] != row[9] or row[8] != row[10] + row[11]):
        raise RuntimeError(f'Incomplete active encounter coverage: {battles}')
    fixture = ('Badge 5, Surf, Mewtwo and Blastoise lv100, encounters enabled' if ACTIVE
               else 'Badge 5, Surf, Repel, route trainers defeated')
    report.write_text(json.dumps({'status': 'passed', 'inputs': len(steps), 'checkpoints': shots,
                                  'steps': steps, 'fixture': fixture, 'battles': battles},
                                 indent=2) + '\n')
    print(f'PASS: {len(steps)} inputs, {len(shots)} screenshots, {route}', flush=True)


if __name__ == '__main__':
    main()
