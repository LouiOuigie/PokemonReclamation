#ifndef GUARD_MASTERS_LEAGUE_H
#define GUARD_MASTERS_LEAGUE_H

#include "global.h"
#include "pokemon.h"

void StrengthenMastersLeagueParty(struct Pokemon *party, u16 trainerId, u8 count);
bool8 IsPoweredUpKantoTrainer(u16 trainerId);
void OpenMastersLeague(void);
void SetPlayerArrivalPos(void);
bool8 TrainerShouldExplainMastersLeague(void);

#endif // GUARD_MASTERS_LEAGUE_H
