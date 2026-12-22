#ifndef GUARD_THEFT_H
#define GUARD_THEFT_H

void ClearStolenGoods(void);
void TheftTakeEverything(void);
bool8 TrainerUsesStolenParty(u16 trainerNum);
u8 CreateStolenPartyForBattle(struct Pokemon *party, u16 trainerNum);
void TheftReturnEverything(void);
void TheftReturnLatecomers(void);
u8 StolenPartyHeldBackMon(void);
enum { STOLEN_MON_OBEYS, STOLEN_MON_REFUSES, STOLEN_ACE_WITHDRAWN };
u8 StolenMonRefusesMax(void);
void BufferStolenPartyLead(void);

#endif // GUARD_THEFT_H
