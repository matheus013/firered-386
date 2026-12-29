#include "global.h"
#include "pokemon.h"
#include "training.h"
#include "item.h"
#include "game_settings.h"
#include "random.h"
#include "alpha.h"
#include "script.h"
#include "constants/battle.h"
#include "nuzlocke.h"
#include "event_data.h"
#include "string_util.h"
#include "constants/maps.h"
#include "constants/pokemon.h"
#include "constants/items.h"

#include "data/training_centers.h"

bool8 Training_IsUnlocked(void)
{
    gSpecialVar_Result = TRUE;
    return gSpecialVar_Result;
}

bool8 Training_AreAdvancedEditsUnlocked(void)
{
    return Nuzlocke_IsHardcore() || FlagGet(FLAG_SYS_GAME_CLEAR);
}

bool8 Training_CanEdit(struct Pokemon *mon)
{
    return Training_IsUnlocked() && GetMonData(mon, MON_DATA_SPECIES)
        && !GetMonData(mon, MON_DATA_IS_EGG) && !GetMonData(mon, MON_DATA_SANITY_IS_BAD_EGG)
        && !Nuzlocke_IsDead(mon) && !Nuzlocke_IsOverCap(mon);
}

static void RecalculateWithoutHealing(struct Pokemon *mon)
{
    u16 hp = mon->hp;
    CalculateMonStats(mon);
    if (hp > mon->maxHP)
        hp = mon->maxHP;
    SetMonData(mon, MON_DATA_HP, &hp);
}

bool8 Training_SetNature(struct Pokemon *mon, u8 nature)
{
    u16 tagged = GetMonData(mon, MON_DATA_TRAINING_NATURE);
    if ((tagged & 0xE000) != 0xC000)
        tagged = 0xC000;
    tagged = (tagged & ~31) | nature;
    if (nature >= NUM_NATURES || !Training_AreAdvancedEditsUnlocked() || !Training_CanEdit(mon))
        return FALSE;
    SetMonData(mon, MON_DATA_TRAINING_NATURE, &tagged);
    RecalculateWithoutHealing(mon);
    return TRUE;
}

bool8 Training_SetEVs(struct Pokemon *mon, const u8 *values)
{
    u16 total = 0;
    u8 i;
    if (!Training_CanEdit(mon))
        return FALSE;
    for (i = 0; i < NUM_STATS; i++)
    {
        if (values[i] > 252)
            return FALSE;
        total += values[i];
    }
    if (total > MAX_TOTAL_EVS)
        return FALSE;
    for (i = 0; i < NUM_STATS; i++)
        SetMonData(mon, MON_DATA_HP_EV + i, &values[i]);
    RecalculateWithoutHealing(mon);
    return TRUE;
}

// C-tagged word: nature in bits 0..4, six max flags in 5..10,
// zero Attack/Speed in 11..12. Natural IVs remain in the original substruct.
u8 Training_EffectiveIV(struct Pokemon *mon, u8 stat)
{
    u16 tag = GetMonData(mon, MON_DATA_TRAINING_NATURE);
    if ((tag & 0xE000) == 0xC000)
    {
        if ((stat == STAT_ATK && (tag & 0x800)) || (stat == STAT_SPEED && (tag & 0x1000)))
            return 0;
        if (tag & (32 << stat))
            return 31;
    }
    return GetMonData(mon, MON_DATA_HP_IV + stat);
}

bool8 Training_SetIVs(struct Pokemon *mon, const u8 *values)
{
    u8 i;
    u16 tag;
    if (!Training_AreAdvancedEditsUnlocked() || !Training_CanEdit(mon))
        return FALSE;
    tag = 0xC000 | GetNature(mon);
    for (i = 0; i < NUM_STATS; i++)
    {
        if (values[i] == GetMonData(mon, MON_DATA_HP_IV + i))
            continue;
        if (values[i] == 31)
            tag |= 32 << i;
        else if (values[i] == 0 && (i == STAT_ATK || i == STAT_SPEED))
            tag |= i == STAT_ATK ? 0x800 : 0x1000;
        else
            return FALSE;
    }
    SetMonData(mon, MON_DATA_TRAINING_NATURE, &tag);
    RecalculateWithoutHealing(mon);
    return TRUE;
}

static EWRAM_DATA u16 sRewardItem = 0;
static EWRAM_DATA u8 sRewardDestination = 0;
extern const u8 EventScript_RaidLootBag[];
extern const u8 EventScript_RaidLootPC[];
extern const u8 EventScript_RaidLootFull[];

bool8 Training_TryRaidReward(u8 encounter, u8 stars, u8 outcome)
{
    static const u16 common[] = {ITEM_EV_KIT, ITEM_IV_CAP, ITEM_RAID_MINT, ITEM_ABILITY_CAP};
    if (sRewardDestination || (encounter != ALPHA_RAID && encounter != ALPHA_LEGENDARY_RAID)
        || (outcome != B_OUTCOME_WON && outcome != B_OUTCOME_CAUGHT))
        return FALSE;
    if (encounter == ALPHA_LEGENDARY_RAID || (stars >= 3 && Random() % 10 == 0))
        sRewardItem = ITEM_GOLD_CAP;
    else
        sRewardItem = common[Random() % ARRAY_COUNT(common)];
    if (AddBagItem(sRewardItem, 1))
        sRewardDestination = 1;
    else if (AddPCItem(sRewardItem, 1))
        sRewardDestination = 2;
    else
        sRewardDestination = 3;
    return sRewardDestination != 3;
}

void Training_ReportReward(void)
{
    static const u8 bagEn[] = _("Raid reward in Bag");
    static const u8 bagPt[] = _("Prêmio da raid na Bolsa");
    static const u8 pcEn[] = _("Raid reward sent to PC");
    static const u8 pcPt[] = _("Prêmio da raid no PC");
    static const u8 fullEn[] = _("No room in Bag or PC");
    static const u8 fullPt[] = _("Sem espaço na Bolsa ou PC");
    bool8 pt;
    if (!sRewardDestination)
        return;
    pt = GameSettings_GetLanguage() == GAME_LANGUAGE_PTBR;
    CopyItemName(sRewardItem, gStringVar1);
    StringCopy(gStringVar2, sRewardDestination == 1 ? (pt ? bagPt : bagEn)
        : sRewardDestination == 2 ? (pt ? pcPt : pcEn) : (pt ? fullPt : fullEn));
    ScriptContext_SetupScript(sRewardDestination == 1 ? EventScript_RaidLootBag
        : sRewardDestination == 2 ? EventScript_RaidLootPC : EventScript_RaidLootFull);
    sRewardDestination = 0;
}

// Legacy saves initialized all 32 bytes but only used the first 19. Keep
// those offsets and pack four new counters (0..3) into each remaining byte.
#define LEGACY_CENTER_COUNT 19
#define CENTER_STORAGE_SIZE sizeof(gSaveBlock2Ptr->challenge.centerHeals)
STATIC_ASSERT(ARRAY_COUNT(sTrainingCenters) <= LEGACY_CENTER_COUNT + 4 * (CENTER_STORAGE_SIZE - LEGACY_CENTER_COUNT), CenterStorageCapacity);

static u8 CenterByte(u8 index)
{
    if (index < LEGACY_CENTER_COUNT)
        return index;
    return LEGACY_CENTER_COUNT + (index - LEGACY_CENTER_COUNT) / 4;
}

static u8 CenterShift(u8 index)
{
    if (index < LEGACY_CENTER_COUNT)
        return 0;
    return ((index - LEGACY_CENTER_COUNT) % 4) * 2;
}

static s8 CenterIndex(void)
{
    u16 map = (gSaveBlock1Ptr->location.mapGroup << 8) | (u8)gSaveBlock1Ptr->location.mapNum;
    u8 i;
    for (i = 0; i < ARRAY_COUNT(sTrainingCenters); i++)
        if (sTrainingCenters[i] == map)
            return i;
    return -1;
}

static u8 ReadCenterUses(u8 index)
{
    if (gSaveBlock2Ptr->challenge.careMagic != 0x31455243)
    {
        memset(gSaveBlock2Ptr->challenge.centerHeals, 0, sizeof(gSaveBlock2Ptr->challenge.centerHeals));
        gSaveBlock2Ptr->challenge.careMagic = 0x31455243;
    }
    return (gSaveBlock2Ptr->challenge.centerHeals[CenterByte(index)] >> CenterShift(index)) & 3;
}

u8 Training_GetCenterUses(void)
{
    s8 index = CenterIndex();
    if (!Nuzlocke_IsHardcore() || index < 0)
        return 0;
    return ReadCenterUses(index);
}

void Training_CheckCenter(void)
{
    u8 used;
    gSpecialVar_Result = 0; // Normal or a different healing service.
    if (!Nuzlocke_IsHardcore() || CenterIndex() < 0)
        return;
    used = Training_GetCenterUses();
    if (used >= 3)
        gSpecialVar_Result = 2;
    else
    {
        ConvertIntToDecimalStringN(gStringVar1, 3 - used, STR_CONV_MODE_LEFT_ALIGN, 1);
        gSpecialVar_Result = 1;
    }
}

void Training_UseCenter(void)
{
    s8 index = CenterIndex();
    if (Nuzlocke_IsHardcore() && index >= 0)
    {
        if (ReadCenterUses(index) < 3)
            gSaveBlock2Ptr->challenge.centerHeals[CenterByte(index)] += 1 << CenterShift(index);
    }
}

u16 Training_CopyShopStock(const u16 *source, u16 *dest)
{
    u16 count = 0;
    bool8 found = FALSE;
    while (source[count] != ITEM_NONE)
    {
        dest[count] = source[count];
        if (source[count] == ITEM_RARE_CANDY) found = TRUE;
        count++;
    }
    if (Nuzlocke_IsHardcore() && !found) dest[count++] = ITEM_RARE_CANDY;
    dest[count] = ITEM_NONE;
    return count;
}
