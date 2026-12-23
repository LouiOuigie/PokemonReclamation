#include "global.h"
#include "clock.h"

// Pokémon Reclamation (the project owner, 2026-12-23, #56): the cartridge has no clock chip, so the time of day comes
// from the play time the save already keeps. A day lasts two hours of play: 5 seconds are a minute.
// OPTION's TIME moves the clock by whole hours. That shift is kept in SaveBlock2's localTimeOffset, which Ruby and
// Sapphire used for their clock and FireRed leaves at 0, so older saves and PKHeX are fine (ADR 0003).
// Play time stops at 999:59:59, and the clock with it; TIME still moves it then.

#define SECONDS_PER_CLOCK_MINUTE 5
#define MINUTES_PER_DAY          (HOURS_PER_DAY * 60)
#define NEW_GAME_HOUR            10

// Minutes since midnight, if the clock were shifted by so many hours.
u32 GetClockMinutesWithShift(u32 shiftHours)
{
    u32 played = (gSaveBlock2Ptr->playTimeHours * 60 + gSaveBlock2Ptr->playTimeMinutes) * 60 + gSaveBlock2Ptr->playTimeSeconds;

    return (played / SECONDS_PER_CLOCK_MINUTE + (NEW_GAME_HOUR + shiftHours) * 60) % MINUTES_PER_DAY;
}

u32 GetClockMinutes(void)
{
    return GetClockMinutesWithShift(GetClockShift());
}

enum TimeOfDay GetTimeOfDayAt(u32 minutes)
{
    u32 hour = minutes / 60;

    if (hour < 4 || hour >= 20)
        return TIME_NIGHT;
    if (hour < 10)
        return TIME_MORNING;
    if (hour < 17)
        return TIME_DAY;
    return TIME_EVENING;
}

enum TimeOfDay GetTimeOfDay(void)
{
    return GetTimeOfDayAt(GetClockMinutes());
}

u32 GetClockShift(void)
{
    return (u8)gSaveBlock2Ptr->localTimeOffset.hours % HOURS_PER_DAY;
}

void SetClockShift(u32 hours)
{
    gSaveBlock2Ptr->localTimeOffset.hours = hours;
}
