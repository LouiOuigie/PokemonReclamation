# Playtesting handoff (LouiOuigie/PokemonTBD#77), 23 December, about 23:40 UTC

## The owner's limits now
- At most **two players at once**. Start no replacement while two or more are running.
- Use the cheaper models only (the players so far ran at low effort).
- Aim at **untested areas such as the post-game**, not full runs.
- Keep all saves and evidence.
- Earlier decisions that still hold: `river` keeps the route-finder; keep the Johto Elite Four's levels; Oak's line about the 60 species stays; do not raise cave encounter rates or an Olivine hint again; the Ice Path's difficulty is fine.

## Where everything is
- Evidence: branch `playtest/2026-12-22-pilot`, folder `docs/playtest-2026-12-22-pilot/`. `README.md` has every finding, newest first.
- **Cartridge saves: `saves/NAME.sav`.** Only 14 hold a game: bramble, briar, clover, dill, heath, hyssop, larch, laurel, otter, river, sage, sedge, summit, tansy, tide, wren. The other files are blank because those players never saved, so their record is the state file below. A save can be older than where the player stopped.
- Exact stopping places: `NAME/end-N/state.ss`, highest N. A state loads only on the ROM it was made on; `session.json` or the README names the commit.
- Newest build used: main `7993e4c3c`.

## To carry on in a fresh session
1. Check out the current main, then build one start: `tools/reclamation.py rebuild-all <start> --no-release`.
2. Make a session from a save: `tools/reclamation.py emu new NAME roms/pokefirered-debug-<start>.gba --sav .../saves/NAME.sav --boot`, then check `emu state NAME` against the README.
3. A player is a separate headless agent that may only run its own copy of `supervisor-tools/pad.py` (blind, or full with the route-finder), read its screenshots, and edit its `notes.md`. `NAME/prompt-*.md` are the briefs.

## Players

**No player is running.**

| Player | Where it stands | Next |
|---|---|---|
| `river` | Full game on one save, route-finder. Vermilion pier before Oak, 80 species; lost to him 3 times | Prepare, up to 3 more tries, then Johto. Brief ready: `river/prompt-22.md`. A full run, so not first under the new limits |
| `laurel` | After the story, clock 321: 7 of 8 Masters League Leaders, Ho-Oh and Mew caught | Giovanni, then the Masters Elite Four (post-game) |
| `heath` | Masters League, 3 Leaders; May stopped it at Sabrina 3 times; little money | Needs a plan to train first |
| `otter` | Masters Elite Four, stopped at Agatha 3 times | Another team or preparation |
| `hyssop` | Five badges; Jasmine beat it 6 times; no money | Train, or try Mahogany |
| `tansy` | Seven badges, lost in the Ice Path's first floor | Paused |
| `bramble` | Eight badges, in Johto's Victory Road, team 39-54, saved at its entrance | A full run; not first |
| `sage` | Two badges, lost among the holes in Goldenrod's Gym; saved at Goldenrod's Center | A full run; not first |
| `nettle` | Route 30, no badge, never saved | A full run; not first |

## Suggested next two players (post-game)
1. `laurel` (route-finder): beat Giovanni and take on the Masters Elite Four.
2. A new blind player from the `whirlislands` start with the FAQ allowed: find Lugia. Two players without it never did.

## Not yet tested
- Masters Elite Four beyond Agatha; Lance there was never reached.
- Mt. Silver to the end: I found no report of anyone beating it.
- Lugia: never found.
- Ho-Oh without the route-finder.
- Scripted battles other than Gold's at the Lighthouse, after the freeze fix (`fc32a5fd4`).

## Open findings (details in README.md)
No crash, freeze or lost progress is open.
- Jasmine is a sharp step up; nothing near Olivine points to an answer for Skarmory.
- After the Radio Tower the Director sends the player to the Tin Tower, the FAQ's badge table says Blackthorn, and no character was heard to name Blackthorn (two players).
- Ice Path first floor: the FAQ's "follow the floor back to the left" hides two dips; players want a landmark.
- Goldenrod's Gym: holes are hard to tell from floor, even with the FAQ.
- A sailor on the Vermilion pier says "Welcome to the S.S. ANNE!" during the voyage to Johto (seen once, not reproduced).
- Cherrygrove's north exit is a one-tile gap that players miss.
- Ilex Forest's north exit and the Farfetch'd chase are hard to follow; Olivine's café with the Strength sailor has no sign.
- Meeting MAX at the Slowpoke Well: losing six Pokémon one by one drags.
- Radio Tower: side staircases work from one row only; shutter switches give no feedback; no heal between the two Executives on 5F.
- A limit of the testing: players read the FAQ as plain text, so its hidden answers are all visible to them.

## Still owed
- The eighth-wave report on #77 (standing approval to post it).
- Anything that crashes or loses a save goes to the development session at once.
