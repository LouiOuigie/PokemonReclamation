#ifndef GUARD_NEW_GAME_H
#define GUARD_NEW_GAME_H

#include "global.h"

extern bool8 gDifferentSaveFile;

void SetTrainerId(u32 trainerId, u8 *dst);
void CopyTrainerId(u8 *dst, u8 *src);
void NewGameInitData(void);
void ResetMenuAndMonGlobals(void);
void Sav2_ClearSetDefault(void);

#ifdef DEBUG_START
enum DebugScenario
{
    DEBUG_SCENARIO_DEFAULT,
    DEBUG_SCENARIO_SUMMONS,
    DEBUG_SCENARIO_RECLAMATION,
    DEBUG_SCENARIO_RADIO_TOWER,
    DEBUG_SCENARIO_ROUTE_34,
};

void DebugQueueScenario(enum DebugScenario scenario);
#endif

#endif // GUARD_NEW_GAME_H
