#include "global.h"
#include "battle.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "event_scripts.h"
#include "overworld.h"
#include "script.h"
#include "event_data.h"
#include "field_screen_effect.h"
#include "constants/maps.h"
#include "constants/region_map_sections.h"

bool8 IsJohtoSafariHabitat(void)
{
    const struct WarpData *location = &gSaveBlock1Ptr->location;
    return location->mapGroup == MAP_GROUP(MAP_JOHTO_SAFARI_ZONE_LOW_MID)
        && location->mapNum >= MAP_NUM(MAP_JOHTO_SAFARI_ZONE_LOW_MID)
        && location->mapNum <= MAP_NUM(MAP_JOHTO_SAFARI_ZONE_TOP_RIGHT);
}

EWRAM_DATA u8 gNumSafariBalls = 0;
EWRAM_DATA u16 gSafariZoneStepCounter = 0;

bool32 GetSafariZoneFlag(void)
{
    return FlagGet(FLAG_SYS_SAFARI_MODE);
}

void SetSafariZoneFlag(void)
{
    FlagSet(FLAG_SYS_SAFARI_MODE);
}

void ResetSafariZoneFlag(void)
{
    FlagClear(FLAG_SYS_SAFARI_MODE);
}

EWRAM_DATA static u8 sFeederSteps = 0;
EWRAM_DATA static u8 sFeederMap = 0;
EWRAM_DATA static bool8 sRentalBike = FALSE;

void FillHoennSafariFeeder(void)
{
    sFeederSteps = 100;
    sFeederMap = gSaveBlock1Ptr->location.mapNum;
}

bool8 HoennSafariFeederActive(void)
{
    return sFeederSteps && GetSafariZoneFlag()
        && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HOENN_SAFARI_ZONE_SOUTH)
        && gSaveBlock1Ptr->location.mapNum == sFeederMap;
}

// FireRed has one bicycle. Loan it only on the reserve's rails and slopes.
static void UpdateSafariBike(void)
{
    s16 x, y;
    u16 tile;
    bool8 onTrack = FALSE;
    if (gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(MAP_HOENN_SAFARI_ZONE_SOUTH))
        return;
    PlayerGetDestCoords(&x, &y);
    tile = MapGridGetMetatileIdAt(x, y);
    if (gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HOENN_SAFARI_ZONE_SOUTH))
        onTrack = (tile >= 652 && tile <= 654) || tile == 656 || tile == 663 || tile == 664;
    if (gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HOENN_SAFARI_ZONE_NORTH))
        onTrack = tile == 657 || tile == 665 || tile == 669;
    if (onTrack && TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_ON_FOOT))
    {
        SetPlayerAvatarTransitionFlags(PLAYER_AVATAR_FLAG_MACH_BIKE);
        sRentalBike = TRUE;
    }
    else if (!onTrack && sRentalBike)
    {
        if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_MACH_BIKE))
            SetPlayerAvatarTransitionFlags(PLAYER_AVATAR_FLAG_ON_FOOT);
        sRentalBike = FALSE;
    }
}

void EnterSafariMode(void)
{
    sFeederSteps = 0;
    sRentalBike = FALSE;
    IncrementGameStat(GAME_STAT_ENTERED_SAFARI_ZONE);
    SetSafariZoneFlag();
    gNumSafariBalls = 30;
    gSafariZoneStepCounter = 600;
}

void ExitSafariMode(void)
{
    sFeederSteps = 0;
    sRentalBike = FALSE;
    ResetSafariZoneFlag();
    gNumSafariBalls = 0;
    gSafariZoneStepCounter = 0;
}

bool8 SafariZoneTakeStep(void)
{
    if (GetSafariZoneFlag() == FALSE)
        return FALSE;
    if (sFeederSteps)
        sFeederSteps--;
    UpdateSafariBike();
    // A pending exit must never roll zero back to 65535 steps.
    if (gSafariZoneStepCounter != 0)
        gSafariZoneStepCounter--;
    if (gSafariZoneStepCounter == 0)
    {
        ScriptContext_SetupScript(SafariZone_EventScript_TimesUp);
        return TRUE;
    }
    return FALSE;
}

void SafariZoneRetirePrompt(void)
{
    ScriptContext_SetupScript(SafariZone_EventScript_RetirePrompt);
}

void CB2_EndSafariBattle(void)
{
    if (gNumSafariBalls != 0)
    {
        SetMainCallback2(CB2_ReturnToField);
    }
    else if (gBattleOutcome != B_OUTCOME_CAUGHT)
    {
        RunScriptImmediately(SafariZone_EventScript_OutOfBallsMidBattle);
        WarpIntoMap();
        gFieldCallback = FieldCB_SafariZoneRanOutOfBalls;
        SetMainCallback2(CB2_LoadMap);
    }
    else
    {
        ScriptContext_SetupScript(SafariZone_EventScript_OutOfBalls);
        ScriptContext_Stop();
        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);
    }
}

bool8 IsHoennSafariHabitat(void)
{
    return GetCurrentRegionMapSectionId() == MAPSEC_SAFARI_ZONE;
}
