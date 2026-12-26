#ifndef GUARD_CONSTANTS_CASTAWAY_H
#define GUARD_CONSTANTS_CASTAWAY_H

// VAR_CASTAWAY_SCENE: from the Theft to PROF. ELM's lab. 0 before it, and in saves made past it
// when the player still woke up in the lab.
#define CASTAWAY_SCENE_SHORE        1 // thrown off the ship: washes up in NEW BARK TOWN
#define CASTAWAY_SCENE_IN_BED       2 // wakes up in GOLD's room
#define CASTAWAY_SCENE_UPSTAIRS     3 // up, GOLD is waiting downstairs
#define CASTAWAY_SCENE_MET_GOLD     4 // told to go and see PROF. ELM

// SetPlayerCastaway's VAR_0x8004; all but the last are animations of the castaway sprite
#define CASTAWAY_ASHORE 0
#define CASTAWAY_ADRIFT 1
#define CASTAWAY_ASLEEP 2
#define CASTAWAY_AWAKE  3
#define CASTAWAY_UP     4 // the player's usual sprite

#endif // GUARD_CONSTANTS_CASTAWAY_H
