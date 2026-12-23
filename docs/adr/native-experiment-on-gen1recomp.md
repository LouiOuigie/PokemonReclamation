# Native experiment: the native version follows the ROM hack (unnumbered: main owns the ADR numbers)

The story is the important part of PokemonTBD; FireRed was picked because it was a good way to tell it. On 2026-12-07 the Theft and the Reclamation were rebuilt on Gen1Recomp's FireRed runtime (a native re-implementation of the game, fed from a clean FireRed ROM) to find out whether a Gen1Recomp fork or mod gives players a better experience, or makes the game easier to build (`recomp/HANDOFF.md`). The scene works with no engine change. What a full port would cost is decided by content: the engine cannot import the ROM hack, accepts no new tilesets for FireRed, and plays a mod's music only from audio files. The project owner decided the following on 2026-12-08.

## Decisions

- **The ROM hack ships while we experiment.** The native version is judged on whether players get a better experience or the game gets easier to build.
- **One source of truth.** Dialogue, teams, tuning and progression come from PokemonTBD (`pokeTBD/`), unless the project owner explicitly asks to try something different in native.
- **Fork the engine freely.** Change whatever the engine or the mod needs and get it working for our game first. Useful patches are offered upstream once the port is complete and it is known which changes are worth keeping. (This replaces the first answer of the same day, "upstream first".)
- **The next experiment is New Bark Town and Route 29**: New Bark with PokemonTBD's actual tiles, characters, events and music, then a walk onto Route 29 and back. The second map is there to measure how much of the New Bark work is reused. A substantial engine change is fine if it makes the next ten maps straightforward.
- **Budget: four sessions**, then a review of what can be played, what took the most effort, and how much easier the second map was. Audio work is expected; the result must be heard in the game.
- **Mac is enough for this experiment.** iPhone play is wanted later: any decision that would make it substantially harder must be flagged when it is made.
- **Sealed boxes leave the PC.** What matters: the PC works for the Johto team during the Lockout, the Kanto Pokemon cannot be reached early, and the same Pokemon come back exactly once while the Johto party stays in hand. The engine cannot hide boxes, so the sealed Pokemon are kept in the save's mod data and return to the front boxes at the Reclamation.

## Checkpoints

After each playable stage: commit and push to `experiment/gen1recomp` in PokemonTBD. An engine change is pushed first to a branch on our Gen1Recomp fork, then the parent's updated submodule pin. Each checkpoint comes with the launch command and one thing to try.

## The camera (asked 2026-12-08)

Free rotation around the characters does not exist for FireRed at engine commit `a2a5d73f`. The engine has perspective tilt (key `3`: off, 15, 35, 50 degrees) and zoom (`-`, `=`, `4`). A third-party FireRed/LeafGreen voxel mod (Gummygamer/gen1recomp-voxel-frlg, read on 2026-12-08, not installed) states that its camera does not rotate, because movement is map-relative, and needs an engine change that stock upstream lacks. Rotation would be our own engine work.

## Considered Options

- **Port now**: rejected. No path for Johto's tiles is known yet, and the engine is a beta kept by mostly one author whose activity fell in the last month.
- **Stop now**: rejected. The story risk is retired cheaply; one bounded experiment answers the content risk.
- **Draw Johto with FireRed's tiles**: not chosen. It would work today but gives up Johto's look, which the ROM hack already has.

## Consequences

- The facts about the engine in `recomp/HANDOFF.md` come from reading its source at `a2a5d73f`; they must be re-checked when the submodule moves.
- The engine's licence (GPLv3 with extra terms) requires a credit line in any fork and forbids reusing its launcher; a fork of ours needs its own way to start the game (today: `recomp/play.sh`).
- iPhone, flagged: the engine's iPhone route is a sideloaded app re-signed every 7 days on a free Apple ID. A fork of ours would have to be built and signed by us.

## What the New Bark Town and Route 29 experiment found (2026-12-11)

The round trip is playable and was built twice. First as a mod fed by exporters from the ROM
hack's files (two maps, their people, events and music; Route 29 cost one line once New Bark Town
worked). Then, after measuring that 966 of the 970 addresses hard-coded in the engine's FireRed
importer are named symbols present in the ROM hack's build, by importing the ROM hack's own ROM
through a 384-line change in our engine fork: all 200 added maps, 1082 trainers and 372 songs in
22 seconds, with doors, scripts and trainer battles working as data. What stays hand work on
either route is the ROM hack's C code. Details and commands: `recomp/HANDOFF.md`; open questions:
`recomp/QUESTIONS.md`. No decision is recorded here yet: the project owner chooses the route.

## What the whole-story experiment found (2026-12-22)

The ROM hack's ROM (main `b429df5f4`) is imported by the engine fork, and `native/mod/` supplies
what the hack does in C (about 7,200 lines of Lua). Every implemented original scene on the
checklist (`tools/native.py scenes`, 30 entries) can be played; 28 pass, 2 are partial. Each
entry's note says what was shortened, set by hand or not tested.

**Decided by the project owner on 2026-12-22: ship FireRed.** The FireRed ROM is the 2026-12-29
release; this branch stays as the candidate for what comes after version 1. The experiment is shelved until
then. How to pick it up: `HANDOFF.md`. The case for switching after 1.0: issue #116.

### Measured, same machine, same day, both sides already built once (`native/measure.sh`)

| Task | ROM hack | Native |
|---|---|---|
| Change a line of dialogue and see it in its scene | 11 s build + 12 s emulator = 23 s | 33 s build and import + 24 s run = 57 s |
| Change a battle rule and test it | 11.5 s build + 12 s emulator = 24 s | 24 s run, no build |
| Open another story point | 11 s build | 17 s run, no build |
| Every native driver, pass or fail | no equivalent single command | 399 s, 40 drivers, one command |

So native does not make everyday edits faster. The commands compared are not identical tests: the
native ones check the outcome, the ROM one takes pictures. What is easier natively is adding things
the GBA has no room for, and changing a rule without a build.

### Keeping up with main

One day of main's changes: new scripts, text and an object arrived with the import, by themselves.
One C change (a full PC at the Reclamation, issue 113) had to be written again in Lua. While both
versions exist, every change to the hack's C is done twice.

### What blocks a switch

1. **The iPhone.** The owner plays there. Our importer is also switched on by environment variables
   and reads the ROM's symbols during play, which a phone app cannot do yet (`HANDOFF.md`). The engine has an iPhone app, but ours was never built or
   run: it needs Xcode, which this Mac lacks, and the app is sideloaded. A ROM patch opens in any emulator.
2. **Nobody has played it through.** The scenes are tested one by one, many from a scenario start,
   with most battles shortened. There is no start-to-finish run and no play test by a person beyond
   the first Theft and New Bark builds.
3. **How players get it.** Each player would have to supply a FireRed ROM, apply our patch, and import
   it; no installer for our fork exists. The engine's licence asks for its credit line and does not
   allow its launcher to be reused.
4. **The engine moves and has bugs.** 73 upstream commits in this stretch (merged without a conflict),
   and several FireRed errors found and fixed in our fork along the way.
5. **Known differences**: sealed PC boxes are not hidden during the Lockout, the Magnet Train's fade
   has a fixed length, the Mystic Ticket is not given at the Hall of Fame, the Unown puzzles and the
   Bug Contest use ordinary menus, signs use the dialogue frame.

### What would reopen the decision

Our build running on the owner's iPhone, one person playing from New Game to the Reclamation, and a
version 2 idea that the GBA cannot hold. The team's history is such an idea only in full: six
Pokemon with a few bytes each might fit the roughly 360 bytes ADR 0003 has left; a record on every
boxed Pokemon does not.
