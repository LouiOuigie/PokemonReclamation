# Parallel pilot, 2026-12-22 (#77)

Game and tools: main at `6d1c11ca`. Three players started together at 23:40 UTC. The supervisor read their logs and saves; players saw only their brief and assignment.

| Session | Start | Result | Losses | Play time | Calls |
|---|---|---|---|---|---|
| `tide` | League, supplied party and bag, no shopping | Beat Will on attempt 3 | 2 | about 4 min | 55 (72 s in the emulator) |
| `ember` | Same save, shopping allowed | Beat Will on attempt 2 | 1 | about 4 min | 70 (74 s in the emulator) |
| `fern` | Oak's Summons, blind | Stopped by Louie on the Vermilion pier, before a new badge | 0 | about 6 min | 106 (33 s in the emulator) |

## Second set

At 23:46 UTC Louie asked for a different player model, so three fresh players started at 23:48 from the same saves. Keep the two sets apart: the players' model and the way into the battle both changed.

| Session | Start | Result | Losses | Play time |
|---|---|---|---|---|
| `reef` | Same save as `tide`, no shopping | Beat Will on attempt 1 | 0 | about 2 min |
| `cinder` | Same save, told to shop before its first attempt | Beat Will on attempt 1 | 0 | about 2 min |
| `wren` | Oak's Summons, blind: buttons and screenshots only | Still playing when this was written | | |

- `cinder` bought 10 Revives and 8 Full Heals (19800) and used 1 Full Heal and 1 Hyper Potion. The starting bag already held both kinds, so the purchases did not decide this win.
- `reef` used 1 Awakening, 1 Hyper Potion and 2 Full Restores. Three of its five fainted.
- **Tool fault, seen twice:** in battle, `use` with a sleep cure says "would have no effect: nothing used", but the item is spent and the sleep is cured (`cinder/commands.log`, 23:49:39; `reef/commands.log`, 23:49:27).
- **Hint given to `reef` and `cinder`:** enter the battle with `wait battle-menu 1500` instead of `mash A`.

## First set, notes

**Seen in the logs and saves**

- `ember` bought nothing (18620 left = 20000 - 7080 for the loss + 5700 for the win). Both players had the same conditions, so this pair does not measure shopping.
- `tide` used 1 Full Restore, `ember` 6. Neither used a Revive.
- `ember` won with one Pokemon standing out of five, `tide` with four.
- Both let `mash A` run past Will's introduction into the battle, so it chose the first moves. `text` stopped there with "a menu or scene opened".
- `use FULL_RESTORE Typhlosion` failed once for `ember`: "no party screen opened" (`ember/commands.log`, line 840). Not reproduced yet.

- `fern` followed Oak's clue from the lab to the Vermilion pier, by flying. Its notes say Oak will battle before boarding; it was stopped before any such battle began.
- `fern` spent about 6 calls on button presses that seemed ignored after a wait or menu change, and about 6 finding Pallet Town's north exit (its own counts).

**Why it ended:** Louie stopped `fern` at 23:46 UTC and asked to wait for the player model he wanted. No further players were started.

**Help given:** none. `fern` ran the memory-reading `state` command once on Route 1, against its screen-only brief. It printed the map name, coordinates and party, so treat its choice to fly to Vermilion as not fully blind.

## Files

Each player has `commands.log` (every command, its output and seconds), `notes.md` (their own words, with the line naming their model left out) and one folder per checkpoint holding `session.json` and `state.ss`. The ROM is not included: rebuild it at `6d1c11ca` with `tools/reclamation.py rebuild-all summons league --no-release`, copy a checkpoint folder to `.reclamation/emu/NAME`, and run commands from the project root.
