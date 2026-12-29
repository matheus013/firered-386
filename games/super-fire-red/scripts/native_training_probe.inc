// Linked only into a disposable desktop test program.
#include <stdio.h>
#include "game_settings.h"
#include "nuzlocke.h"
#include "item.h"
#include "new_game.h"
#include "pokemon.h"
#include "training.h"
#include "string_util.h"
#include "constants/items.h"
#include "constants/maps.h"
#include "constants/species.h"

extern char *getenv(const char *);
extern int ProbePcActive(void);
extern int ProbeTrainingPage(void);
static int sHardcore;

static void TrainingBoot(void)
{
    static const u8 name[] = _("TEST");
    sHardcore = getenv("GW_HARDCORE") != NULL;
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName, name);
    StringCopy(gSaveBlock1Ptr->rivalName, name);
    SetMainCallback2(CB2_NewGame);
}

void ProbeTrainingParty(void)
{
    Nuzlocke_ChooseMode(sHardcore ? GAME_MODE_HARDCORE : GAME_MODE_NORMAL);
    GameSettings_SetLanguage(getenv("GW_PTBR") ? GAME_LANGUAGE_PTBR : 0);
    CreateMon(&gPlayerParty[0], SPECIES_BULBASAUR, 5, 15, TRUE, 11, OT_ID_PRESET, 0);
    CreateMon(&gPlayerParty[1], SPECIES_RATTATA, 5, 15, TRUE, 0, OT_ID_PRESET, 0);
    CalculatePlayerPartyCount();
    AddBagItem(ITEM_EV_KIT, 4);
    AddBagItem(ITEM_RAID_MINT, 1);
    AddBagItem(ITEM_IV_CAP, 1);
    AddBagItem(ITEM_GOLD_CAP, 1);
    AddBagItem(ITEM_ABILITY_CAP, 1);
    SetWarpDestination(MAP_GROUP(MAP_VIRIDIAN_CITY_POKEMON_CENTER_1F),
                       MAP_NUM(MAP_VIRIDIAN_CITY_POKEMON_CENTER_1F), -1, 11, 2);
    WarpIntoMap();
}

enum { PROBE_MINT = 1, PROBE_EV = 2, PROBE_GOLD = 4, PROBE_IV = 8, PROBE_ABILITY = 16 };

static int CheckTrainingState(unsigned flags)
{
    struct Pokemon *mon = &gPlayerParty[0];
    return GetMonData(mon, MON_DATA_HP_IV) == 15 && GetMonData(mon, MON_DATA_ATK_IV) == 15
        && GetMonData(mon, MON_DATA_DEF_IV) == 15 && GetMonData(mon, MON_DATA_ABILITY_NUM) == 0
        && GetNature(mon) == ((flags & PROBE_MINT) ? 12 : 11)
        && GetMonData(mon, MON_DATA_HP_EV) == ((flags & PROBE_EV) ? 252 : 0)
        && Training_EffectiveIV(mon, STAT_HP) == ((flags & PROBE_IV) ? 31 : 15)
        && Training_EffectiveIV(mon, STAT_ATK) == ((flags & PROBE_GOLD) ? 31 : 15)
        && Training_EffectiveIV(mon, STAT_DEF) == ((flags & PROBE_GOLD) ? 31 : 15)
        && GetMonData(&gPlayerParty[1], MON_DATA_ABILITY_NUM) == !!(flags & PROBE_ABILITY)
        && BagGetQuantityByItemId(ITEM_EV_KIT) == ((flags & PROBE_EV) ? 1 : 4)
        && BagGetQuantityByItemId(ITEM_RAID_MINT) == !(flags & PROBE_MINT)
        && BagGetQuantityByItemId(ITEM_GOLD_CAP) == !(flags & PROBE_GOLD)
        && BagGetQuantityByItemId(ITEM_IV_CAP) == !(flags & PROBE_IV)
        && BagGetQuantityByItemId(ITEM_ABILITY_CAP) == !(flags & PROBE_ABILITY);
}

// Read-only observers expose the active pages. All edits go through ReadKeys.
static u16 ProbeTrainingKeys(void)
{
    enum { PARTY, MENU, NATURE, EV, IV, CONFIRM };
    struct Step { u8 page; u16 key; u8 apply; };
    static const struct Step normal[] = {
        {PARTY,A_BUTTON}, {MENU,DPAD_UP}, {MENU,A_BUTTON}, // Nature locked
        {MENU,DPAD_DOWN}, {MENU,DPAD_DOWN}, {MENU,A_BUTTON}, // IV locked
        {MENU,DPAD_DOWN}, {MENU,A_BUTTON}, // ability locked
        {MENU,DPAD_UP}, {MENU,DPAD_UP}, {MENU,A_BUTTON},
        {EV,R_BUTTON}, {EV,A_BUTTON}, {CONFIRM,B_BUTTON}, {EV,A_BUTTON},
        {CONFIRM,A_BUTTON,PROBE_EV}, {MENU,0}
    };
    static const struct Step hardcore[] = {
        {PARTY,A_BUTTON}, {MENU,A_BUTTON}, {NATURE,DPAD_DOWN}, {NATURE,A_BUTTON},
        {CONFIRM,B_BUTTON}, {NATURE,A_BUTTON}, {CONFIRM,A_BUTTON,PROBE_MINT},
        {MENU,DPAD_DOWN}, {MENU,A_BUTTON}, {EV,R_BUTTON}, {EV,B_BUTTON},
        {MENU,DPAD_DOWN}, {MENU,A_BUTTON}, {EV,R_BUTTON}, {EV,A_BUTTON},
        {CONFIRM,A_BUTTON,PROBE_EV},
        {MENU,DPAD_DOWN}, {MENU,DPAD_DOWN}, {MENU,A_BUTTON},
        {IV,DPAD_DOWN}, {IV,R_BUTTON}, {IV,DPAD_DOWN}, {IV,R_BUTTON}, {IV,A_BUTTON},
        {CONFIRM,B_BUTTON}, {IV,A_BUTTON}, {CONFIRM,A_BUTTON,PROBE_GOLD},
        {MENU,DPAD_DOWN}, {MENU,DPAD_DOWN}, {MENU,A_BUTTON}, {IV,R_BUTTON}, {IV,A_BUTTON},
        {CONFIRM,A_BUTTON,PROBE_IV},
        {MENU,DPAD_UP}, {MENU,A_BUTTON}, {CONFIRM,A_BUTTON}, // Bulbasaur has no second ability.
        {MENU,B_BUTTON}, {PARTY,DPAD_DOWN}, {PARTY,A_BUTTON}, {MENU,DPAD_UP}, {MENU,A_BUTTON},
        {CONFIRM,B_BUTTON}, {MENU,A_BUTTON}, {CONFIRM,A_BUTTON,PROBE_ABILITY}, {MENU,0}
    };
    static int frames, pc, step, flags, done;
    const struct Step *next;
    if (done || ++frames < 300) return 0;
    if (frames == 300) return DPAD_UP;
    if (!pc && !ProbePcActive()) return frames % 28 == 0 ? A_BUTTON : 0;
    pc++;
    if (pc == 28 || pc == 56) return DPAD_DOWN;
    if (pc == 84) return A_BUTTON;
    if (pc < 180 || (pc - 180) % 12) return 0;
    next = &(sHardcore ? hardcore : normal)[step];
    if (ProbeTrainingPage() != next->page || !CheckTrainingState(flags))
    {
        printf("FAIL training step=%d page=%d expected=%d flags=%d\n", step, ProbeTrainingPage(), next->page, flags);
        fflush(stdout);
        done = 1;
        return 0;
    }
    if (!next->key)
    {
        printf("PASS training mode=%d language=%d flags=%d\n", sHardcore, GameSettings_GetLanguage(), flags);
        fflush(stdout);
        done = 1;
    }
    flags |= next->apply;
    step++;
    return next->key;
}

