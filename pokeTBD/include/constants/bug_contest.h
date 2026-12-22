#ifndef GUARD_CONSTANTS_BUG_CONTEST_H
#define GUARD_CONSTANTS_BUG_CONTEST_H

// The Bug-Catching Contest in the National Park (Crystal's engine/events/bug_contest/).
// src/bug_contest.c holds the contest's state; the gate and park scripts drive it.

// VAR_BUG_CONTEST
#define BUG_CONTEST_OFF      0
#define BUG_CONTEST_RUNNING  1   // the player is catching in NationalPark_BugContest
#define BUG_CONTEST_JUDGING  2   // over: the results are read out in the Route 36 gate

#define BUG_CONTEST_BALLS    20
#define BUG_CONTEST_MINUTES  20  // of the game's play-time clock
#define NUM_BUG_CONTESTANTS  10  // Crystal's; 5 of them take part each time

// special BugContest_Enter -> VAR_RESULT
#define BUG_CONTEST_ENTER_OK       0
#define BUG_CONTEST_ENTER_FAINTED  1   // the first POKéMON can't battle
#define BUG_CONTEST_ENTER_EGG      2   // the first POKéMON is an EGG

// special BugContest_TakeCatch -> VAR_RESULT
#define BUG_CONTEST_NO_CATCH       0   // nothing caught in the last battle
#define BUG_CONTEST_FIRST_CATCH    1   // kept
#define BUG_CONTEST_SECOND_CATCH   2   // ask whether to switch (BugContest_SwitchCatch)

// special BugContest_ReturnMons -> VAR_RESULT: what happened to the caught POKéMON
#define BUG_CONTEST_CATCH_NONE     0
#define BUG_CONTEST_CATCH_PARTY    1
#define BUG_CONTEST_CATCH_PC       2

#endif // GUARD_CONSTANTS_BUG_CONTEST_H
