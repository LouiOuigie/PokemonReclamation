# Running a playtest

Give a fresh player **only** the [blind brief](blind.md) for discovery, pacing or unaided decisions. For a specific check with known setup, give the [accelerated brief](accelerated.md). The helper may read memory internally in either mode. Blind players see only what the game shows them. Keep setup output private, including the location printed by `--boot` and the coordinates printed by `play.py`.

## First hour for Louie’s Claude

You supervise. Start three fresh subagents in parallel, each with its own emulator session. Give each player only their brief and assignment below. Keep this plan, other reports and the question you’re investigating out of blind players’ context. If a player already saw the answers, record that exposure and use someone fresh for the blind test.

Before **each new run**, pull and rebase on the latest main (`git pull --rebase origin main` from a clean main checkout). Record the commit with `git rev-parse HEAD`. Rebuild if it changed. If you skip the update, record the specific reason with the revision.

For example, resume an existing emulator checkpoint on its original build, or pin a build to reproduce a bug or compare two strategies. If another player still needs that checkout, use a separate checkout for the fresh run or wait. Keep the evidence branch separate from the build checkout.

Finish the [headless setup](../../README.md#headless-playtesting-on-linux-and-macos) through `emu build`. Run the following once from the project root with unused session names. Players share the built files. Keep those files unchanged while sessions depend on them.

```sh
tools/reclamation.py lint
tools/reclamation.py rebuild-all summons league --no-release
tools/reclamation.py emu new fern summons --boot
tools/reclamation.py emu new tide league --boot
tools/reclamation.py emu new ember league --boot
```

Copy the matching brief into each assignment. Ask each player to report after 30 minutes, at the goal or at a red flag, whichever comes first.

| Session | Brief | Assignment to send |
|---|---|---|
| `fern` | Blind | Follow the game’s clues. Stop when you earn your first new badge. Tell me where you hesitated. |
| `tide` | Accelerated | Try to beat the first League opponent with the supplied party and bag. No shopping or cheats. Record what you used. |
| `ember` | Accelerated | Try to beat the first League opponent with the supplied party. You may shop first. Record purchases and what you used. No cheats. |

Use this pair to check the setup and collect observations. Two different players can make different battle choices. To isolate the effect of supplies, repeat from the same checkpoint with the same strategy.

At each report, keep the current session available. Resume it, fork a paused save using the copy steps below, or give the slot to a fresh player. Let unaffected players continue. At one hour, report time spent, distinct outcomes, blockers and the next assignments in [#77](https://github.com/LouiOuigie/PokemonReclamation/issues/77). If calls queue or usage limits interrupt players, reduce concurrency. Increase it only when the extra player adds useful coverage per hour.

## Allocate time across the campaign

Budget **active player-minutes**. Count each player’s elapsed time including decisions and emulator calls, excluding pauses between assignments. Three concurrent players active for 20 minutes use 60 player-minutes in 20 minutes of wall time. Track run counts separately. If available, report emulator execution time separately too.

Start with these shares over several waves. Each segment counts once.

- **10% full journeys.** Occasionally start a new game in Pallet Town and carry that save through recovery. Resume in chunks. Keep the same player for discovery whenever possible. Rotate Kanto starters between journeys.
- **30% Johto journeys.** Start at Oak’s Summons and play forward. Vary Johto starters and playstyles. The debug start repeats the same Kanto team. Use different naturally earned saves to test attachment to different teams.
- **60% focused checks.** Branch before decisions. Change one factor such as a route, purchase or party member. Include fresh puzzle attempts and different team matchups.

Rebalance hourly. Shift time away from repeated results toward untried choices, new fixes and unresolved blockers. If a full journey dominates, pause at a checkpoint and resume later. Keep the separate [release check](https://github.com/LouiOuigie/PokemonReclamation/issues/102) on one normal save using the actual patched candidate.

## Getting past wild battles

For assisted play or a supervisor checking a route, use `tools/reclamation.py py tools/play.py NAME run` to choose RUN in a wild battle. Check the result because escape can fail. To walk to a tile and attempt to flee along the way, use `tools/reclamation.py py tools/play.py NAME "travel X Y"`. Replace `NAME` with the session name and `X Y` with the destination coordinates.

The helper sets the battle menu cursor directly. Keep blind players on normal controls. Try the shortcut on a copy if you need to investigate their route.

## Respond to red flags

- **Crash, freeze, apparent softlock or unexpected loss of progress.** Stop that player immediately. Preserve the last good session and evidence of the failure. Reproduce on a copy before trying a workaround.
- **Three consecutive losses to one opponent.** Pause before a fourth attempt. Record team, levels, supplies and what changed between attempts. Continue past three only for a planned retry experiment with an explicit limit.
- **No clear objective, repeated helper failure or a need for prolonged grinding.** Get the player’s explanation before offering help. Try direct controls on a copy to separate helper errors from game problems. Record grinding time separately.

Keep a pre-help copy. Record every hint, edit or takeover. Resume assisted play separately and use a fresh player when the next discovery needs to remain blind. Capture the first reaction before sharing the hypothesis.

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

Use the same format across players. Write `unknown` for missing measurements. Label each branch with its parent session and checkpoint.

```text
revision | session / parent | player / mode | start → goal | party / levels | active minutes | losses / grinding | help / skips | outcome / evidence
```

Keep human and AI results side by side in separate rows. Split at each intervention. Include failures. Compare like starts and keep assisted and unassisted totals separate. For example, a natural loss, helper win and fresh player’s discovery are three observations.

### Compare recorded calls offline (#89)

The supervisor can compare one or more `commands.log` files without running the game. Give each file an optional inclusive range of calls, counting from 1. For example, the first 40 calls for each player cover Will in the December 22 pilot.

```sh
tools/reclamation.py play-stats reef/commands.log:1-40 cinder/commands.log:1-40
```

Each tab-separated column describes one segment. A call can request several commands. A failed command may skip the rest. Logged runtime sums the durations reported by the wrapper. The span between timestamps includes pauses and excludes time beyond the last timestamp. Neither measures active player time.

The report uses the last recorded `state` and `bag` within each range and identifies their call numbers. They can predate the goal. For accelerated runs, request both at each checkpoint. For blind runs, keep this information private and use a copy of the checkpoint if you need to inspect it. Missing observations are unknown. Keep the row above for context, fights, interventions and outcomes.

A run that ends at Brock is a focused check. If the same save continues toward the Reclamation and return home, count the segments once as a full Kanto+Johto journey in progress.
