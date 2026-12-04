#ifndef GUARD_CHEATS_H
#define GUARD_CHEATS_H

#include "event_data.h"

// Debug cheats, toggled from the START menu's CHEATS entry. They exist only in
// debug-start builds: in a release build CheatOn is always FALSE, so every hook
// compiles away and the cheat flags stay unused.
#ifdef DEBUG_START
#define CheatOn(flag) FlagGet(flag)
void OpenCheatsMenu(void);
void CheatAdjustDamage(u8 battler);
#else
#define CheatOn(flag) FALSE
#define CheatAdjustDamage(battler)
#endif

#endif // GUARD_CHEATS_H
