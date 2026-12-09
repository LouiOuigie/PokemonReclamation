# The native version is an experiment that follows the ROM hack

On 2026-12-07 the Theft and the Reclamation were rebuilt on Gen1Recomp's FireRed runtime (a native re-implementation of the game, fed from a clean FireRed ROM) to see whether porting the whole mod is worth it (`recomp/HANDOFF.md`). The scene works with no engine change. What a full port would cost is decided by content, not story: the engine cannot import the ROM hack, accepts no new tilesets for FireRed, and plays a mod's music only from audio files. The project owner decided the following on 2026-12-08, one question at a time.

## Decisions

- **The ROM hack ships; the native version has to earn its place.** It is judged on what it adds for a player, written down before more is built, and dropped if that is not worth rebuilding Johto.
- **One source of truth.** Dialogue, tuning and teams change in `pokeTBD/` only. The native mod copies from it and never leads.
- **Engine changes go upstream first.** What upstream declines lives on a local branch `pokemontbd` in `gen1recomp/`, pinned by the parent repository.
- **The next experiment is tilesets, and only tilesets**: New Bark Town on the native runtime with its real tiles, by whatever engine change it takes, with the cost measured.
- **Budget: two sessions.** If New Bark's tiles are not on screen by then, the ROM hack stays the only version. The Theft and Reclamation result stays on the branch `experiment/gen1recomp` as a record either way.
- **Mac only for now.** The native version does not carry the iPhone requirement until the tileset question is answered (its iPhone route is sideloading, re-signed every 7 days on a free Apple ID).
- **Sealed boxes leave the PC.** The engine cannot hide boxes, so the sealed Pokemon are kept in the save's mod data during the Lockout and return to the front boxes at the Reclamation. The result after the win matches the ROM.

## Considered Options

- **Port now**: rejected. No path for Johto's tiles is known yet, and the engine is a beta kept by mostly one author whose activity fell in the last month.
- **Stop now**: rejected. The story risk is retired cheaply; one bounded experiment answers the content risk.
- **Draw Johto with FireRed's tiles**: not chosen for the experiment. It would work today but gives up Johto's look, which the ROM hack already has.

## Consequences

- The facts about the engine in `recomp/HANDOFF.md` come from reading its source at `a2a5d73f`; they must be re-checked when the submodule moves.
- A local engine branch has no remote of ours. It must be pushed to a fork before the worktree is removed.
