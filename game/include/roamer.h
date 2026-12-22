#ifndef GUARD_ROAMER_H
#define GUARD_ROAMER_H

#include "global.h"

enum { ROAMER_RAIKOU, ROAMER_ENTEI, NUM_ROAMERS };   // Pokémon Reclamation: Crystal's two roaming beasts

void ClearRoamerData(void);
void ClearRoamerLocationData(void);
void InitRoamer(void);
void UpdateLocationHistoryForRoamer(void);
void RoamerMoveToOtherLocationSet(void);
void RoamerMove(void);
bool8 IsRoamerAt(u8 mapGroup, u8 mapNum);
void CreateRoamerMonInstance(void);
bool8 TryStartRoamerEncounter(void);
void UpdateRoamerHPStatus(struct Pokemon *mon);
void SetRoamerInactive(void);
void GetRoamerLocation(u8 *mapGroup, u8 *mapNum);
u16 GetRoamerLocationMapSectionId(u16 species);
struct Roamer *GetEncounterRoamer(void);
bool8 IsRoamerActive(void);
bool8 HasCaughtLegendaryBeasts(void);

#endif // GUARD_ROAMER_H
