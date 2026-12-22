# Running a playtest

Give a fresh player **only** the [blind brief](blind.md) for discovery, pacing or unaided decisions. For a specific check with known setup, give the [accelerated brief](accelerated.md). The helper may read memory internally in either mode. Blind players see only what the game shows them. Keep setup output private, including the location printed by `--boot` and the coordinates printed by `play.py`.

## Choose a start

Follow the [build and headless setup](../../README.md#development) through `emu build`. From the project root use unused names. Running `emu new` again replaces the session. Keep the same ROM throughout.

**Full Kanto journey** — start a new game from the title. Let the player handle the intro and all choices. For a first check-in, stop after earning the first badge, then resume the same session.

```sh
tools/reclamation.py build
tools/reclamation.py emu new river release
```

**Short check** — start at Oak’s Summons. Stop once the player can walk out of the lab. Substitute another debug start such as `route34` in both commands for a different scene.

```sh
tools/reclamation.py rebuild-all summons --no-release
tools/reclamation.py emu new brook summons --boot
```

For human runs on a handheld emulator use a fresh save with `game/pokefirered.gba` for Kanto or `tools/reclamation.py build-playtest summons` and `roms/pokefirered-debug-playtest.gba` for the short check.

Across full runs rotate the three Kanto starters and vary later starter choices too. Try a small core that pushes ahead, a balanced six that explores and a collector who rotates catches. Record actual choices and any assigned constraints. A preset party cannot measure team-building.

## Hand back control after Silver

Example for a player stuck against Silver at the League. Pause between commands. Keep `river` untouched and work on a copy. Use fresh destination names. For handhelds export separate save states before and after help.

```sh
cd .reclamation/emu
mkdir helper && cp river/session.json river/state.ss helper/
cd ../..
tools/reclamation.py emu run helper "frames 2" --quiet --shot --no-save
```

Have the helper play only the requested battle. Stop immediately after winning, before advancing the next dialogue. Log the last natural attempt, helper inputs or strategy, retries, items spent and any edits with before/after values. Save a screenshot and copy only the session metadata and state to a clean session.

```sh
tools/reclamation.py emu run helper "frames 2" --quiet --shot --no-save
cd .reclamation/emu
mkdir lake && cp helper/session.json helper/state.ss lake/
cd ../..
tools/reclamation.py emu run lake "frames 2" --quiet --shot --no-save
```

Check that the screen matches. Give a new person or fresh agent context the blind brief and this message alone.

> Resume `lake`. You just beat Silver. Follow the game’s cues for ten minutes. Tell me what you think comes next, what led you there and where you hesitated.

Keep the intervention log private. A fresh player can test the next clue blind. Credit the win to the helper and label the inherited state assisted.

## Record one row per segment

Keep human and AI results side by side in separate rows. Split at each intervention. Record build, session, player, mode, assistance, goal, party and levels, elapsed time, losses, outcome, evidence and skips or changes. Include failures. Compare like starts and keep assisted and unassisted totals separate. For example, a natural loss, helper win and fresh player’s discovery are three observations.
