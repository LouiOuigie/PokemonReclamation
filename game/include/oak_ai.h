#ifndef GUARD_OAK_AI_H
#define GUARD_OAK_AI_H

#include "global.h"

void OakForgetEverything(void);
void OakSawMove(u8 battler, u16 move);
u8 OakChooseReplacement(void);
u8 OakChooseSwitch(void);
u8 OakChooseMove(void);

#endif // GUARD_OAK_AI_H
