"""Run the game's EV routines with stubbed bag, party and battle dependencies."""
from pathlib import Path
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
STUBS = r"""
#include <assert.h>
#include <stdint.h>
#include <stdlib.h>
#include "constants/pokemon.h"
#include "constants/items.h"
#include "constants/item_effects.h"
#include "constants/hold_effects.h"
typedef uint16_t u16;
typedef uint8_t u8, bool8;
enum { FALSE, TRUE, FLAG_SYS_GAME_CLEAR };
struct Pokemon { u16 field[128]; };
static struct { u8 inBattle; } gMain;
static struct { u8 holdEffect; } gEnigmaBerries[1];
static struct { struct { u8 holdEffect; } enigmaBerry; } save, *gSaveBlock1Ptr = &save;
static struct {
    int evYield_HP, evYield_Attack, evYield_Defense, evYield_Speed, evYield_SpAttack, evYield_SpDefense;
} gSpeciesInfo[] = {{2, 0, 0, 0, 0, 0}};
static int calculated, hardcore, cleared, incense, pokerus;
static int GetMonData(struct Pokemon *m, int f, void *unused) { return m->field[f]; }
static void SetMonData(struct Pokemon *m, int f, const u8 *v) { m->field[f] = *v; }
static void CalculateMonStats(struct Pokemon *m) { calculated++; }
static int Nuzlocke_IsHardcore(void) { return hardcore; }
static int FlagGet(int flag) { assert(flag == FLAG_SYS_GAME_CLEAR); return cleared; }
static int CheckBagHasItem(int item, int n) { assert(item == ITEM_LAX_INCENSE && n == 1); return incense; }
static int CheckPartyHasHadPokerus(struct Pokemon *m, int mask) { return pokerus; }
static int ItemId_GetHoldEffect(int item) { return item == ITEM_MACHO_BRACE ? HOLD_EFFECT_MACHO_BRACE : 0; }
"""
TEST = r"""
int main(void)
{
    assert(ITEM6_ADD_EV == 10);
    for (int value = 0; value <= 255; ++value)
        for (int total = value; total <= 510; ++total) {
            int expected = 0;
            while (expected < 10 && value + expected < 252 && total + expected < 510)
                ++expected;
            assert(LimitEVGain(value, total, ITEM6_ADD_EV) == expected);
        }
    int berries[] = {ITEM_POMEG_BERRY, ITEM_KELPSY_BERRY, ITEM_QUALOT_BERRY,
                     ITEM_TAMATO_BERRY, ITEM_HONDEW_BERRY, ITEM_GREPA_BERRY};
    for (int i = 0; i < NUM_STATS; i++) {
        struct Pokemon m = {0};
        for (int j = 0; j < NUM_STATS; j++) m.field[MON_DATA_HP_EV + j] = 80;
        gMain.inBattle = 1;
        assert(ResetBerryHasNoEffect(&m, berries[i], TRUE));
        gMain.inBattle = 0;
        m.field[MON_DATA_IS_EGG] = 1;
        assert(ResetBerryHasNoEffect(&m, berries[i], TRUE));
        m.field[MON_DATA_IS_EGG] = 0;
        assert(!ResetBerryHasNoEffect(&m, berries[i], FALSE));
        assert(m.field[MON_DATA_HP_EV + i] == 80);
        assert(!ResetBerryHasNoEffect(&m, berries[i], TRUE));
        assert(ResetBerryHasNoEffect(&m, berries[i], TRUE));
        assert(calculated == i + 1);
        for (int j = 0; j < NUM_STATS; j++) assert(m.field[MON_DATA_HP_EV+j] == (j == i ? 0 : 80));
    }
    for (int mask = 0; mask < 16; ++mask) {
        struct Pokemon m = {0};
        hardcore = mask & 1;
        cleared = mask & 2;
        incense = mask & 4;
        if (mask & 8) m.field[MON_DATA_HELD_ITEM] = ITEM_LAX_INCENSE;
        MonGainEVs(&m, 0);
        assert(m.field[MON_DATA_HP_EV] == ((mask == 5 || mask == 6 || mask == 7) ? 0 : 2));
    }
    struct Pokemon m = {0};
    incense = 0;
    pokerus = 1;
    m.field[MON_DATA_HELD_ITEM] = ITEM_MACHO_BRACE;
    MonGainEVs(&m, 0);
    assert(m.field[MON_DATA_HP_EV] == 8);
    m.field[MON_DATA_HP_EV] = 251;
    MonGainEVs(&m, 0);
    assert(m.field[MON_DATA_HP_EV] == 252);
    m.field[MON_DATA_HP_EV] = 255;
    MonGainEVs(&m, 0);
    assert(m.field[MON_DATA_HP_EV] == 255);
    m.field[MON_DATA_HP_EV] = 5;
    m.field[MON_DATA_ATK_EV] = m.field[MON_DATA_DEF_EV] = 252;
    MonGainEVs(&m, 0);
    assert(m.field[MON_DATA_HP_EV] == 6);
}
"""


def test_ev_training():
    source = (ROOT/'src/pokemon.c').read_text(encoding='utf8')
    helpers = source[source.index('static u16 LimitEVGain('):source.index('bool8 PokemonUseItemEffects(')]
    battle = source[source.index('void MonGainEVs('):source.index('u16 GetMonEVCount(')]
    assert source.count('evDelta = LimitEVGain(data, evCount, itemEffect[idx++]);') == 2
    assert source.count('if (LimitEVGain(data, GetMonEVCount(mon), itemEffect[idx++]) == 0)') == 2
    item = (ROOT/'src/item.c').read_text(encoding='utf8')
    menu = (ROOT/'src/party_menu.c').read_text(encoding='utf8')
    assert 'return FieldUseFunc_Medicine;' in item and 'return ITEM_TYPE_PARTY_MENU;' in item
    for signature in ('static bool8 IsHPRecoveryItem(u16 item)',
                      'static void GetMedicineItemEffectMessage(u16 item)',
                      'u8 GetItemEffectType(u16 item)'):
        function = menu.split(signature + '\n{', 1)[1].split('\n}', 1)[0]
        assert 'if (item >= ITEM_POMEG_BERRY && item <= ITEM_TAMATO_BERRY)' in function
    assert 'EV_ITEM_RAISE_LIMIT' not in source
    with tempfile.TemporaryDirectory() as temp:
        binary = Path(temp)/'ev_test'
        subprocess.run([os.environ.get('CC', 'cc'), '-std=c99', '-I', ROOT/'include',
                        '-x', 'c', '-', '-o', binary], input=STUBS+helpers+battle+TEST,
                       text=True, check=True)
        subprocess.run([binary], check=True)
    print('PASS EV caps, six berry resets, 16 lock combinations, battle bonuses and legacy values')


if __name__ == '__main__':
    test_ev_training()

