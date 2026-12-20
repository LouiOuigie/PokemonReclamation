#ifndef GUARD_OAK_BATTLE_H
#define GUARD_OAK_BATTLE_H

#include "global.h"
#include "pokemon.h"

bool8 IsOakLastBattle(void);
void TrainOakParty(struct Pokemon *party, u16 trainerId);
u8 OakHeldBackMon(void);
u8 GetTrainerItemUses(u16 item);
bool8 OakShouldRevive(void);

#endif // GUARD_OAK_BATTLE_H
