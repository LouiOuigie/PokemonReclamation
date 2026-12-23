# Repeating the play-tool faults

Each folder has a save (`session.json`, `state.ss`) and `log.log`, the commands run from it. Load a save only on the build its log names.

| Folder | Build | Command | What goes wrong |
|---|---|---|---|
| `hold` | `6d1c11cab` | `hold ORAN_BERRY AMPHAROS` | "no ORAN_BERRY in the bag" although `bag` lists it |
| `teach` | `6d1c11cab` | `teach TM13 POLIWRATH WHIRLPOOL` | Whirlpool is an HM move, so nothing is taught, and the question is left open on screen |
| `switch-prompt` | `b429df5f4` | `auto 1`, `press B` | "Will DEBUG change POKeMON?" never advances |
| `buy` | `6d1c11cab` | `buy FULL_RESTORE 1` with a shop menu already open | "shop cursor did not reach FULL_RESTORE". With the menu closed first, it buys |
| `text-first-question` | `a12f8a3d` | `press A`, `text 60` at Elm's table | The first line seen is "You'll take CYNDAQUIL, the FIRE POKeMON?". `text` skips its stop on the first line (`and i`), presses A and answers YES. Changed `aspen`'s starter |

The saves are supervisor copies made after the players' runs.
