# Repeating the play-tool faults

Each folder has a save (`session.json`, `state.ss`) and `log.log`, the commands run from it. Load a save only on the build its log names.

| Folder | Build | Command | What goes wrong |
|---|---|---|---|
| `hold` | `6d1c11cab` | `hold ORAN_BERRY AMPHAROS` | "no ORAN_BERRY in the bag" although `bag` lists it |
| `teach` | `6d1c11cab` | `teach TM13 POLIWRATH WHIRLPOOL` | Whirlpool is an HM move, so nothing is taught, and the question is left open on screen |
| `switch-prompt` | `b429df5f4` | `auto 1`, `press B` | "Will DEBUG change POKeMON?" never advances |
| `buy` | `6d1c11cab` | `buy FULL_RESTORE 1` with a shop menu already open | "shop cursor did not reach FULL_RESTORE". With the menu closed first, it buys |
| `text-first-question` | `a12f8a3d` | `press A`, `text 60` at Elm's table | The first line seen is "You'll take CYNDAQUIL, the FIRE POKeMON?". `text` skips its stop on the first line (`and i`), presses A and answers YES. Changed `aspen`'s starter |
| `use-stops-at-prompt` | `a12f8a3d`, summons | `use POTION PIDGEY` in a trainer battle | "no party screen opened"; the bag waits at USE / CANCEL. One more `press A` goes on. Same with the tool from `0964d4d1`. Inferred from the code: the A press that should choose USE is lost |
| `auto-disabled-move` | `a12f8a3d`, blackthorn | `auto 3` | Kadabra disables THUNDERPUNCH; `auto` chooses it again until "stopped: 60 turns" |
| `goto-goldenrod-gym` | ROM `6d1c11ca`, tool `a12f8a3d` | `goto 8 4` | "a person stands in the only way", but the west side is open: (0,7), (2,7), (2,4), then row 1 east. After beating Victoria at (0,5) and walking to (2,4), `goto 8 4` finds the rest |

The saves are supervisor copies made after the players' runs.
