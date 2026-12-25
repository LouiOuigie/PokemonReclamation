#ifndef GUARD_MASTERS_LEAGUE_H
#define GUARD_MASTERS_LEAGUE_H

#include "global.h"
#include "pokemon.h"
#include "constants/masters_league.h"

void StrengthenMastersLeagueParty(struct Pokemon *party, u16 trainerId, u8 count);
u16 GetPartyTrainer(u16 trainerId);
bool8 IsPoweredUpKantoTrainer(u16 trainerId);
u8 GetJohtoTrainerLevel(u16 trainerId);
bool8 IsReturningJohtoTrainer(u16 trainerId);
bool8 IsGrownUpJohtoTrainer(u16 trainerId);
u16 GetLastStage(u16 species, u32 personality);
void TryBringBackJohtoTrainers(void);
void OpenMastersLeague(void);
void SetPlayerArrivalPos(void);
u16 TrainerShouldExplainMastersLeague(void);
u16 CountBeatenMastersLeaders(void);
u16 BufferMastersLeadersLeft(void);

#endif // GUARD_MASTERS_LEAGUE_H
