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

### On through the League

`reef` and `cinder` carried on from their own saves until their first loss. Both beat all four of the Elite Four and lost to Champion Silver.

| Session | Revives after Will | Money spent | Lost to | Silver's Pokemon beaten | Healing items left |
|---|---|---|---|---|---|
| `reef` (never shopped) | 8 | 0 | Silver, first try | 1 (Sneasel) | 2 Full Restores |
| `cinder` (shopped before Will) | 18 | 19800 | Silver, first try | 4 (Sneasel, Gengar, Swampert, Magneton); Crobat at 12/48 of its bar | 1 Super Potion, 2 Potions |

- Seen: Silver's Swampert (level 63) beat all five of `reef`'s Pokemon. `cinder` needed two long stints with Poliwrath, and Silver healed Swampert once with a Full Restore.
- Levels at the end: 56 to 60 (`reef`), 56 to 61 (`cinder`). Silver's seen: Sneasel 59, Crobat 60, Gengar 61, Magneton 61, Swampert 63.
- Concluded: the supplied team has no move that hits Swampert hard. It is a preset team, so this says little about a team a player builds.
- One run each: the extra Revives went with a deeper run, but this does not prove they caused it.
- **Tool gaps:** the move-learning prompt suggests `learn MOVE`, which the players' control script did not allow (the supervisor's omission). `use` does nothing while the game asks whether to change POKeMON.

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
