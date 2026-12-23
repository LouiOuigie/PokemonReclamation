# Goldenrod Department Store: the elevator always starts at "Now on: 1F"

Found by `dill`, playing blind on `e86f04621`: it walked in from 5F and the panel said "Now on: 1F" (`entered-from-5F.png`).

- Cause, from the code: `GetElevatorFloor` in `game/src/field_specials.c` knows Celadon's store but not Goldenrod's, so the floor stays at its default, 4, which is 1F.
- Effect: a wrong label on first use after walking in from 2F-5F. Choosing 1F from there skips the ride, by the script, but the door still leads to 1F, since the way out is set first. After one ride the label is right.
- Harmless: nobody is stuck or sent to a wrong floor. 
- **Fixed by the development session in `5b58ebea9`, rechecked by the supervisor:** walking in from 1F, 3F and 5F now shows 1F, 3F and 5F (`after-fix.png`).
