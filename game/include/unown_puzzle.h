#ifndef GUARD_UNOWN_PUZZLE_H
#define GUARD_UNOWN_PUZZLE_H

// Special: opens the Ruins of Alph sliding-panel puzzle for the picture in
// VAR_0x8004 (UNOWN_PUZZLE_*). Use with `waitstate`; on return VAR_RESULT is
// TRUE if the picture was completed, FALSE if the player quit.
void UnownPuzzle(void);

#endif // GUARD_UNOWN_PUZZLE_H
