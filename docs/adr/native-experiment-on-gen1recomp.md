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
