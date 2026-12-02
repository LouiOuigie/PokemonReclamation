#ifndef GUARD_THEFT_H
#define GUARD_THEFT_H

void ClearStolenGoods(void);
void TheftTakeEverything(void);
bool8 TrainerUsesStolenParty(u16 trainerNum);
u8 CreateStolenPartyForBattle(struct Pokemon *party);
void BufferStolenPartyLead(void);

#endif // GUARD_THEFT_H
