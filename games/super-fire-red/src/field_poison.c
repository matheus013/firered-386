#include "global.h"
#include "nuzlocke.h"
#include "gflib.h"
#include "strings.h"
#include "task.h"
#include "field_message_box.h"
#include "script.h"
#include "event_data.h"
#include "fldeff.h"
#include "party_menu.h"
#include "field_poison.h"
#include "constants/battle.h"

// Modern rule: walking while poisoned stops at 1 HP and cures the poison instead of fainting.
static EWRAM_DATA u8 sPoisonSurvivors = 0;
static const u8 sText_PkmnSurvivedPoison[] = _("{STR_VAR_1} survived the\npoisoning!\pThe poison faded away!\p");

static bool32 IsMonValidSpecies(struct Pokemon *pokemon)
{
    u16 species = GetMonData(pokemon, MON_DATA_SPECIES_OR_EGG);
    if (species == SPECIES_NONE || species == SPECIES_EGG)
        return FALSE;
    return TRUE;
}

static bool32 AllMonsFainted(void)
{
    int i;

    struct Pokemon *pokemon = gPlayerParty;
    for (i = 0; i < PARTY_SIZE; i++, pokemon++)
        if (IsMonValidSpecies(pokemon) && GetMonData(pokemon, MON_DATA_HP))
            return FALSE;
    return TRUE;
}

static void FaintFromFieldPoison(u8 partyIdx)
{
    struct Pokemon *pokemon = gPlayerParty + partyIdx;
    u32 status = STATUS1_NONE;
    AdjustFriendship(pokemon, FRIENDSHIP_EVENT_FAINT_OUTSIDE_BATTLE);
    SetMonData(pokemon, MON_DATA_STATUS, &status);
    GetMonData(pokemon, MON_DATA_NICKNAME, gStringVar1);
    StringGet_Nickname(gStringVar1);
}

static bool32 MonFaintedFromPoison(u8 partyIdx)
{
    struct Pokemon *pokemon = gPlayerParty + partyIdx;
    if (IsMonValidSpecies(pokemon) && pokemon->hp == 0 && !Nuzlocke_IsOverCap(pokemon) && GetAilmentFromStatus(GetMonData(pokemon, MON_DATA_STATUS)) == AILMENT_PSN)
        return TRUE;
    return FALSE;
}

#define tState   data[0]
#define tPartyId data[1]

static void Task_TryFieldPoisonWhiteOut(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    switch (tState)
    {
    case 0:
        for (; tPartyId < PARTY_SIZE; tPartyId++)
        {
            if (sPoisonSurvivors & (1 << tPartyId))
            {
                sPoisonSurvivors &= ~(1 << tPartyId);
                GetMonData(gPlayerParty + tPartyId, MON_DATA_NICKNAME, gStringVar1);
                StringGet_Nickname(gStringVar1);
                ShowFieldMessage(sText_PkmnSurvivedPoison);
                tState++;
                return;
            }
            if (MonFaintedFromPoison(tPartyId))
            {
                FaintFromFieldPoison(tPartyId);
                ShowFieldMessage(gText_PkmnFainted3);
                tState++;
                return;
            }
        }
        tState = 2;
        break;
    case 1:
        if (IsFieldMessageBoxHidden())
            tState--;
        break;
    case 2:
        if (AllMonsFainted())
            gSpecialVar_Result = TRUE;
        else
            gSpecialVar_Result = FALSE;
        ScriptContext_Enable();
        DestroyTask(taskId);
        break;
    }
}

void TryFieldPoisonWhiteOut(void)
{
    CreateTask(Task_TryFieldPoisonWhiteOut, 80);
    ScriptContext_Stop();
}

s32 DoPoisonFieldEffect(void)
{
    int i;
    u32 hp;

    struct Pokemon *pokemon = gPlayerParty;
    u32 numPoisoned = 0;
    u32 numFainted = 0;
    sPoisonSurvivors = 0;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (IsMonValidSpecies(pokemon)
            && GetAilmentFromStatus(GetMonData(pokemon, MON_DATA_STATUS)) == AILMENT_PSN
            && !Nuzlocke_IsOverCap(pokemon)
            && !Nuzlocke_IsDead(pokemon))
        {
            // The public HP getter also reports zero for temporarily locked party members.
            hp = pokemon->hp;
            if (hp == 0)
            {
                numFainted++;
                Nuzlocke_MarkFainted(pokemon);
            }
            else
            {
                if (hp > 1)
                    hp--;
                SetMonData(pokemon, MON_DATA_HP, &hp);
                if (hp == 1)
                {
                    u32 status = STATUS1_NONE;
                    SetMonData(pokemon, MON_DATA_STATUS, &status);
                    sPoisonSurvivors |= 1 << i;
                }
            }
            numPoisoned++;
        }
        pokemon++;
    }
    if (numFainted || numPoisoned)
        FldEffPoison_Start();
    if (numFainted || sPoisonSurvivors)
        return FLDPSN_FNT;
    if (numPoisoned)
        return FLDPSN_PSN;
    return FLDPSN_NONE;
}
