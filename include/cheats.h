#ifndef GUARD_CHEATS_H
#define GUARD_CHEATS_H

#include "event_data.h"

// Debug cheats, toggled from the START menu's CHEATS entry (1-HIT KO also with L or R in battle,
// REPEL with R in the overworld). They exist only in
// debug-start builds: in a release build CheatOn is always FALSE, so every hook
// compiles away and the cheat flags stay unused.
#ifdef DEBUG_START
#define CheatOn(flag) FlagGet(flag)
void OpenCheatsMenu(void);
void CheatAdjustDamage(u8 battler);
bool8 CheatToggleOneHitKoInBattle(void);
#else
#define CheatOn(flag) FALSE
#define CheatAdjustDamage(battler)
#define CheatToggleOneHitKoInBattle() FALSE
#endif

#endif // GUARD_CHEATS_H
