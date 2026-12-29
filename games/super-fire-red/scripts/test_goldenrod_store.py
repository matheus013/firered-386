"""Exercise Goldenrod shopping, stairs and express service in a disposable mGBA build."""
import argparse
from pathlib import Path
import re
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_mart_purchase import PURCHASE
from test_victory_road import run_paths

CITY = 'MAP_JOHTO_GOLDENROD_CITY'
STREET = CITY, 39, 37


def room(floor):
    return CITY + ('_MART' if floor == 1 else f'_DEPARTMENT_STORE_{floor}F')


def walk(path, keys):
    for key in keys:
        _, place, x, y = path[-1]
        button, dx, dy = dict(U=('UP',0,-1), D=('DOWN',0,1), L=('LEFT',-1,0), R=('RIGHT',1,0))[key]
        path.append((button, place, x+dx, y+dy))


def trip(floor):
    path = [STREET, ('UP', room(1), 4, 7)]
    if floor == 1:
        walk(path, 'UUUU')
    else:
        walk(path, 'RRUUUUUR')
        for n in range(2, floor+1):
            path.append(('RIGHT', room(n), 3, 2))
            walk(path, 'RRRRRR' if n < floor else 'RRDDDDR')
    back = []
    for prev, step in zip(path, path[1:]):
        back.append((dict(UP='DOWN', DOWN='UP', LEFT='RIGHT', RIGHT='LEFT')[step[0]], *prev[-3:]))
    return path + back[::-1], len(path)


def lift(floor):
    path = [STREET, ('UP', room(1), 4, 7)]
    walk(path, 'RUUUU')
    path.extend([('UP', room(floor), 6, 2), ('UP', room(1), 5, 3)])
    walk(path, 'DDDDL')
    return path + [('DOWN', *STREET)]


LIFT = """
    if (gPilotCase > SHOP_CASES && (sCoastIndex == sStops[gPilotCase-1]+7 || sCoastIndex == sStops[gPilotCase-1]+8)
        && sCoastFrames < 345)
    {
        bool8 outbound = sCoastIndex == sStops[gPilotCase-1]+7;
        u8 row = outbound ? 4 - (gPilotCase - SHOP_CASES) : 4;
        if (sCoastFrames == 1) gPilotKeys = DPAD_UP;
        if (sCoastFrames == 24 || sCoastFrames == 210) gPilotKeys = A_BUTTON;
        if (sCoastFrames == 120) gPilotShot = outbound ? 91 : 92;
        if (sCoastFrames >= 130 && sCoastFrames < 130 + row*15 && (sCoastFrames - 130) % 15 == 0)
            gPilotKeys = DPAD_DOWN;
        return;
    }
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--ptbr', action='store_true')
    parser.add_argument('--all-items', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Provide a disposable build with DEWFORD_ACTIVE unset')
    out = build/'store'
    out.mkdir(exist_ok=True)
    if args.baseline:
        run_paths(build, out, [trip(1)[0]], True)
        return
    paths, cases, candy = [], [], []
    for floor in range(1,7):
        path, stop = trip(floor)
        name = 'Mart' if floor == 1 else f'DepartmentStore_{floor}F'
        script = driver.GAME/f'data/maps/Johto_GoldenrodCity_{name}/scripts.inc'
        stock = re.findall(r'\.2byte (ITEM_\w+)',script.read_text())
        sentinel = stock.pop()
        assert sentinel == 'ITEM_NONE' and len(stock) == [15,7,6,5,4,4][floor-1]
        face = 'LEFT' if floor == 1 else 'UP'
        for item in stock if args.all_items else stock[:1]:
            paths.append(path)
            cases.append(f'{{{stop}, {item}, DPAD_{face}}}')
        if args.all_items:
            candy.append((path, f'{{{stop}, ITEM_RARE_CANDY, DPAD_{face}}}'))
    normal = len(cases)
    paths = paths*2 + [path for path,_ in candy]
    cases = cases*2 + [case for _,case in candy]
    probe = '''
    static const struct {u16 stop, item, face;} counters[] = {
        %s
    };
    u8 index = gPilotCase - 1;
    ''' % ',\n        '.join(cases)
    purchase = PURCHASE.replace('+ 6 &&','+ counters[index].stop &&').replace(
        'ITEM_ULTRA_BALL','counters[index].item').replace('DPAD_LEFT','counters[index].face')
    purchase = purchase.replace('if (sCoastIndex ==', f'if (gPilotCase <= {len(cases)} && sCoastIndex ==')
    purchase = purchase.replace('gPilotShot = 21;', 'gPilotShot = 81;').replace(
        'gPilotShot = 22;', 'gPilotShot = 82;').replace('gPilotShot = 23;', 'gPilotShot = 83;')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = '#include "money.h"\n#include "item.h"\n#include "constants/items.h"\nextern bool32 CheckHeap(void);\n'
    if args.all_items:
        hook += 'extern u16 PilotShopSelection(void);\n'
        purchase = driver.replace_once(purchase, 'gPilotKeys = A_BUTTON;', '''{
                    u16 selected = PilotShopSelection();
                    gPilotKeys = selected && selected != counters[index].item ? DPAD_DOWN : A_BUTTON;
                }''')
    hook += driver.replace_once(driver.HOOK,anchor,'    {\n'+probe+purchase+'    }\n'+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\nextern volatile u32 gPilotCase;\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase > NUM_COUNTERS ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('NUM_COUNTERS',str(normal))
    if not args.ptbr:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook, anchor, LIFT.replace('SHOP_CASES', str(len(cases)))+anchor)
    paths.extend(lift(floor) for floor in range(2,6))
    shop = build/'src/shop.c'
    original = shop.read_bytes()
    try:
        if args.all_items:
            shop.write_bytes(original + b'''
u16 PilotShopSelection(void)
{
    if (!FuncIsActiveTask(Task_BuyMenu) || gPaletteFade.active)
        return ITEM_NONE;
    return GetShopItemId(sShopData.scrollOffset + sShopData.selectedRow);
}
''')
        with patch.object(driver,'HOOK',hook), patch.object(driver,'SETUP',setup):
            run_paths(build,out,paths)
    finally:
        if args.all_items:
            shop.write_bytes(original)
    verify_checkout(out, normal, len(cases))


def verify_checkout(out, normal, purchases):
    records = re.findall(r'case=(\d+) stage=3 text=([0-9a-f]+)', (out/'emulator.log').read_text())
    assert len(records) == purchases + 4
    balances = []
    for i, (number, raw) in enumerate(records[:purchases], 1):
        row = bytes.fromhex(raw)
        assert int(number) == i and row[8:10] == bytes([1,1]), i
        assert (out/f'sea-case{i}-step82.png').is_file(), i
        balances.append(int.from_bytes(row[10:12], 'little'))
    assert balances[:normal] == balances[normal:2*normal]
    assert balances[2*normal:] == [9999] * (purchases - 2*normal)
    for i in range(purchases + 1, purchases + 5):
        for step in (90, 91):
            assert (out/f'sea-case{i}-step{step}.png').is_file(), (i, step)


if __name__ == '__main__':
    main()
