#ifndef GUARD_CLOCK_H
#define GUARD_CLOCK_H

// Pokémon Reclamation: the in-game clock (src/clock.c).

enum TimeOfDay
{
    TIME_MORNING,   //  4:00 to 10:00
    TIME_DAY,       // 10:00 to 17:00
    TIME_EVENING,   // 17:00 to 20:00
    TIME_NIGHT,     // 20:00 to  4:00
};

#define HOURS_PER_DAY 24

u32 GetClockMinutesWithShift(u32 shiftHours);
u32 GetClockMinutes(void);
enum TimeOfDay GetTimeOfDayAt(u32 minutes);
enum TimeOfDay GetTimeOfDay(void);
u32 GetClockShift(void);
void SetClockShift(u32 hours);

#endif // GUARD_CLOCK_H
