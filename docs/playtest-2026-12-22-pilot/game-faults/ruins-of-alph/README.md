# Ruins of Alph: all four puzzles work; the release notes' draft says only one does

Checked by the supervisor in the emulator on `9d16f6282` (violetcity and reclamation starts), 2026-12-23.
Not a fault of the game: the documents are behind it (`docs/player/release-notes-v1.0.0.md`, "Known limitations", and `docs/johto-status.md`, "Ruins of Alph (parked on 2026-12-02)").

| What | Result |
|---|---|
| Kabuto, Omanyte, Aerodactyl, Ho-Oh panels, each solved piece by piece with buttons (`supervisor-tools/ruins-all-four.py`) | All four solve, and each drops the player into the Inner Chamber |
| Wild Unown after each one alone | Unown met after all four, with other letters than Kabuto's (`unown-after-each.png`) |
| Water Stone in the bag opens Omanyte's wall | Yes; without it the wall stays shut |
| Flash used in Aerodactyl's room opens its wall | Yes |
| Escape Rope used in Kabuto's room opens its wall on the next visit | Yes; walking in by the door, the rope puts the player outside that door |
| Ho-Oh at the front of the party opens Ho-Oh's wall | Not checked; the script for it is there |
| Item room and word room behind each wall, and the way out to the Inner Chamber | All four walked (`four-panels-and-rooms.png`) |
| Inner Chamber's door outside | Works |
| The scientists' lines with all four solved, and the prize for 26 Unown | Not checked here |

In the test for the item and word rooms the "wall opened" flag was set by the tool; the triggers were tested separately, as above.
