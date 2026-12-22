# Parallel pilot, 2026-12-22 (#77)

Game and tools: main at `6d1c11ca`. Three players started together at 23:40 UTC. The supervisor read their logs and saves; players saw only their brief and assignment.

| Session | Start | Result | Losses | Play time | Calls |
|---|---|---|---|---|---|
| `tide` | League, supplied party and bag, no shopping | Beat Will on attempt 3 | 2 | about 4 min | 55 (72 s in the emulator) |
| `ember` | Same save, shopping allowed | Beat Will on attempt 2 | 1 | about 4 min | 70 (74 s in the emulator) |
| `fern` | Oak's Summons, blind | Still playing when this was written | | | |

**Seen in the logs and saves**

- `ember` bought nothing (18620 left = 20000 - 7080 for the loss + 5700 for the win). Both players had the same conditions, so this pair does not measure shopping.
- `tide` used 1 Full Restore, `ember` 6. Neither used a Revive.
- `ember` won with one Pokemon standing out of five, `tide` with four.
- Both let `mash A` run past Will's introduction into the battle, so it chose the first moves. `text` stopped there with "a menu or scene opened".
- `use FULL_RESTORE Typhlosion` failed once for `ember`: "no party screen opened" (`ember/commands.log`, line 840). Not reproduced yet.

**Help given:** none. `fern` ran the memory-reading `state` command once on Route 1, against its screen-only brief. It printed the map name, coordinates and party, so treat its choice to fly to Vermilion as not fully blind.

## Files

Each player has `commands.log` (every command, its output and seconds), `notes.md` (their own words, with the line naming their model left out) and one folder per checkpoint holding `session.json` and `state.ss`. The ROM is not included: rebuild it at `6d1c11ca` with `tools/reclamation.py rebuild-all summons league --no-release`, copy a checkpoint folder to `.reclamation/emu/NAME`, and run commands from the project root.
