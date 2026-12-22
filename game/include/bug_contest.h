#ifndef GUARD_BUG_CONTEST_H
#define GUARD_BUG_CONTEST_H

bool8 BugContest_IsRunning(void);
bool8 BugContest_TakeStep(void);
void BugContest_SetPendingCatch(struct Pokemon *mon);
void BugContest_StatsText(u8 *dest);

#endif // GUARD_BUG_CONTEST_H
