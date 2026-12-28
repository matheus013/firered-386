"""Enter the Herb Shop, fan club and shipyard, exercise services and walk back."""
import argparse
from pathlib import Path
from unittest.mock import patch
import test_dewford_journey as driver
from test_hoenn_mart_purchase import PURCHASE
from test_rustboro_interiors import TALK, Walk
from test_victory_road import run_paths

LAVA = 'MAP_HOENN_LAVARIDGE_TOWN'
SLATE = 'MAP_HOENN_SLATEPORT_CITY'
HERBS = ('ENERGY_POWDER','ENERGY_ROOT','HEAL_POWDER','REVIVAL_HERB')
ORDERS = HERBS + HERBS + ('RARE_CANDY',)


def shop():
    w = Walk(12,16,LAVA+'_HERB_SHOP',(3,7),LAVA)
    w.go('U3')
    stop = len(w.path)
    w.go('D2 R4')
    w.inspect()
    w.go('L3 D1')
    w.leave()
    return w,stop


def club():
    w = Walk(4,27,SLATE+'_POKEMON_FAN_CLUB',(6,10),SLATE)
    w.go('U2 L2 U3 R1')
    w.inspect('RIGHT')
    w.go('L1 U2 R2')
    w.inspect()
    w.go('R4 D2 R1')
    w.inspect()
    w.go('D3 L4 D2')
    w.leave()
    return w


def yard():
    base = SLATE+'_STERNS_SHIPYARD_'
    w = Walk(26,39,base+'1F',(2,14),SLATE)
    w.go('U4 R8 U2')
    w.inspect()
    w.go('D2 L7 U5 R1')
    w.inspect('RIGHT')
    w.go('L1 U3')
    w.stairs(base+'2F')
    w.go('R4 D2')
    w.inspect('RIGHT')
    w.go('D5 L6')
    w.inspect('LEFT')
    w.go('R5 U7 L3')
    w.stairs(base+'1F')
    w.go('D12')
    w.leave()
    return w


PROBE = """
u16 HerbCursor(void)
{
    if (gPaletteFade.active || !FuncIsActiveTask(Task_BuyMenu))
        return 0xffff;
    return sShopData.scrollOffset + sShopData.selectedRow;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--en',action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if build == driver.GAME or not (build/'pokefirered.elf').exists() or driver.ACTIVE:
        parser.error('Use a disposable game copy with DEWFORD_ACTIVE unset')
    out = build/'coastal'
    out.mkdir(exist_ok=True)
    store,stop = shop()
    if args.baseline:
        run_paths(build,out,[[w.start] for w in (store,club(),yard())],True)
        return
    paths,visits = [],[]
    for w in [store]*len(ORDERS)+[club(),club(),yard()]:
        paths.append(w.path)
        start = len(visits)
        visits.extend(['{0,0}']*len(w.path))
        for i,(step,answer) in enumerate(w.actions):
            visits[start+step] = f'{{{121+i},{answer}}}'
    decl = ('#include "money.h"\n#include "item.h"\n#include "constants/items.h"\n'
            'extern bool32 CheckHeap(void);\nextern u16 HerbCursor(void);\n'
            'static const struct {u8 shot,answer;} sVisit[] = {'+','.join(visits)+'};\n'
            'static const u16 sHerbs[] = {'+','.join('ITEM_'+i for i in ORDERS)+'};\n')
    buy = PURCHASE.replace('if (sCoastIndex ==','if (gPilotCase <= ARRAY_COUNT(sHerbs) && sCoastIndex ==')
    buy = buy.replace('+ 6 &&',f'+ {stop} &&').replace('DPAD_LEFT','DPAD_UP')
    buy = buy.replace('ITEM_ULTRA_BALL','sHerbs[gPilotCase-1]')
    buy = buy.replace('                gPilotKeys = A_BUTTON;', '''            {
                u16 pos = HerbCursor();
                u8 target = gPilotCase <= 4 ? gPilotCase - 1 : gPilotCase - 5;
                if (pos == target) gPilotShot = 24;
                gPilotKeys = pos < target ? DPAD_DOWN : A_BUTTON;
            }''')
    anchor = '    if (gMain.callback1 != CB1_Overworld) return;'
    hook = decl+driver.replace_once(driver.HOOK,anchor,buy+anchor)
    anchor = '    if (arrived && field && surf == step->surfing)'
    hook = driver.replace_once(hook,anchor,TALK+anchor)
    setup = '#include "game_settings.h"\n#include "money.h"\n#include "nuzlocke.h"\n'
    setup += driver.replace_once(driver.SETUP,'    WarpIntoMap();','''
    WarpIntoMap();
    Nuzlocke_ChooseMode(gPilotCase >= 5 && gPilotCase <= 9 ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    SetMoney(&gSaveBlock1Ptr->money, 10000);
    GameSettings_SetLanguage(GAME_LANGUAGE_PTBR);
    gSaveBlock2Ptr->optionsTextSpeed = OPTIONS_TEXT_SPEED_FAST;''')
    setup = setup.replace('    CalculatePlayerPartyCount();','''
    CalculatePlayerPartyCount();
    if (gPilotCase == 11)
    {
        u8 ribbon = TRUE;
        SetMonData(gPlayerParty, MON_DATA_EFFORT_RIBBON, &ribbon);
    }''',1)
    if args.en:
        setup = setup.replace('GAME_LANGUAGE_PTBR','GAME_LANGUAGE_EN')
    p = build/'src/shop.c'
    original = p.read_bytes()
    try:
        p.write_bytes(original+PROBE.encode())
        with patch.object(driver,'HOOK',hook),patch.object(driver,'SETUP',setup):
            run_paths(build,out,paths)
    finally:
        p.write_bytes(original)
    for i in range(1,len(ORDERS)+1):
        assert (out/f'sea-case{i}-step22.png').is_file(), i
    print(sum(len(p)-1 for p in paths),'steps')


if __name__ == '__main__':
    main()
