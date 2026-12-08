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
    // In story order, as the Cheats menu lists them.
    DEBUG_SCENARIO_SUMMONS,
    DEBUG_SCENARIO_SENDOFF,
    DEBUG_SCENARIO_VIOLET_CITY,
    DEBUG_SCENARIO_AZALEA_TOWN,
    DEBUG_SCENARIO_ILEX_FOREST,
    DEBUG_SCENARIO_ROUTE_34,
    DEBUG_SCENARIO_ROUTE_37,
    DEBUG_SCENARIO_ECRUTEAK_GYM,
    DEBUG_SCENARIO_ROUTE_38,
    DEBUG_SCENARIO_ROUTE_40,
    DEBUG_SCENARIO_OLIVINE_GYM,
    DEBUG_SCENARIO_ROUTE_42,
    DEBUG_SCENARIO_MAHOGANY,
    DEBUG_SCENARIO_MAHOGANY_GYM,
    DEBUG_SCENARIO_RADIO_TOWER,
    DEBUG_SCENARIO_WHIRL_ISLANDS,
    DEBUG_SCENARIO_TIN_TOWER,
    DEBUG_SCENARIO_ICE_PATH,
    DEBUG_SCENARIO_BLACKTHORN,
    DEBUG_SCENARIO_ROUTE_45,
    DEBUG_SCENARIO_RECLAMATION,
    DEBUG_SCENARIO_COUNT,
};

void DebugQueueScenario(enum DebugScenario scenario);
#endif

#endif // GUARD_NEW_GAME_H
