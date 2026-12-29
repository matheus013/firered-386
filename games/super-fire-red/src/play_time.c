#ifdef FIRERED_DESKTOP
#include <SDL2/SDL_timer.h>
#endif
#include "play_time.h"
#include "daycare.h"
#include "main.h"
static u8 sActiveSeconds;
#ifdef FIRERED_DESKTOP
static u32 sEggTimestamp;
#endif

static void UpdateBreedingClock(void)
{
#ifdef FIRERED_DESKTOP
    // Discard long pauses and limit fast-forward to wall time.
    u32 now = SDL_GetTicks();
    if (now - sEggTimestamp < 1000)
        return;
    sEggTimestamp = now;
#else
    static u8 frames;
    if (++frames < 60)
        return;
    frames = 0;
#endif
    if (sActiveSeconds)
    {
        sActiveSeconds--;
        Daycare_TickPerfectEgg();
    }
}

static u8 sPlayTimeCounterState;

enum
{
    STOPPED,
    RUNNING,
    MAXED_OUT,
};

void PlayTimeCounter_Reset(void)
{
    sPlayTimeCounterState = STOPPED;
    sActiveSeconds = 0;
    gSaveBlock2Ptr->playTimeHours = 0;
    gSaveBlock2Ptr->playTimeMinutes = 0;
    gSaveBlock2Ptr->playTimeSeconds = 0;
    gSaveBlock2Ptr->playTimeVBlanks = 0;
}

void PlayTimeCounter_Start(void)
{
#ifdef FIRERED_DESKTOP
    sEggTimestamp = SDL_GetTicks();
#endif
    sPlayTimeCounterState = RUNNING;
    if (gSaveBlock2Ptr->playTimeHours > 999)
        PlayTimeCounter_SetToMax();
}

void PlayTimeCounter_Stop(void)
{
    sPlayTimeCounterState = STOPPED;
}

void PlayTimeCounter_Update(void)
{
    if (sPlayTimeCounterState != STOPPED)
    {
        if (gMain.newKeys)
            sActiveSeconds = 60;
        UpdateBreedingClock();
    }
    if (sPlayTimeCounterState == RUNNING)
    {
        gSaveBlock2Ptr->playTimeVBlanks++;
        if (gSaveBlock2Ptr->playTimeVBlanks > 59)
        {
            gSaveBlock2Ptr->playTimeVBlanks = 0;
            gSaveBlock2Ptr->playTimeSeconds++;
            if (gSaveBlock2Ptr->playTimeSeconds > 59)
            {
                gSaveBlock2Ptr->playTimeSeconds = 0;
                gSaveBlock2Ptr->playTimeMinutes++;
                if (gSaveBlock2Ptr->playTimeMinutes > 59)
                {
                    gSaveBlock2Ptr->playTimeMinutes = 0;
                    gSaveBlock2Ptr->playTimeHours++;
                    if (gSaveBlock2Ptr->playTimeHours > 999)
                        PlayTimeCounter_SetToMax();
                }
            }
        }
    }
}

void PlayTimeCounter_SetToMax(void)
{
    sPlayTimeCounterState = MAXED_OUT;
    gSaveBlock2Ptr->playTimeHours = 999;
    gSaveBlock2Ptr->playTimeMinutes = 59;
    gSaveBlock2Ptr->playTimeSeconds = 59;
    gSaveBlock2Ptr->playTimeVBlanks = 59;
}
