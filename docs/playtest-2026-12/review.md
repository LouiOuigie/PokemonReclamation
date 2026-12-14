# Review of the two Haiku playthroughs, and what to do next (2026-12-13)

Written by Louie's main ROM session after taking over the cloud session "Haiku release game playthrough".
Evidence is in this folder (`README.md`, `legs.md`, `run1-notes.md`, `run2-notes.md`, `timing-replay.md`,
`checkpoints.tsv`). "Checked here" means I ran it in the emulator on this Mac; "reported" means it comes
from the cloud session's files and I did not re-run it.

## 1. The handoff

**Asked.** Four messages to the cloud supervisor: push everything and keep the fixes separate; write down
the evidence before any refactoring; say who decided what; time the helper for #77; give the failing and
passing evidence for Vince and the PC; check the frozen saves against the roamer bug; push three small
benchmark checkpoints.

**Returned.** Both repos were already clean and pushed (project `bd82b26`, game `0829dab`). Then
`ada38f5` and `a9759aa`: this folder. Messages with the Vince and PC evidence and the Linux setup.
The roamer check came back after this was first written (below, section 3). The benchmark checkpoints came too (`bench/`, merged).

**Checked here.** The branch tips and their ancestry; the helper (smoke test, section 3); Vince and the PC
fix (section 3); the timing claim's arithmetic. Not checked: anything that needs the cloud's checkpoints.

**At risk of being lost** (exists only in the cloud container):

| What | Size | Why it matters |
|---|---|---|
| 221 checkpoints (`state.ss` + `session.json` each) | about 110 MB | The only way to replay any moment of either run |
| The session transcripts (supervisor and every tester) | 168 MB | The only source for per-leg reports, the brief each leg got, per-leg timing before leg 37, and how often `auto`/`goto` decided for the tester |
| `rom-run2.gba` and its `.sym` | 21 MB | Rebuildable from game `5a927b6` |

Two access limits, both for Louie to lift or accept:
- The cloud session's own permission checker refused the script that reads its transcripts, so its timeline
  rests on checkpoint times and what it still had in context.
- Since messaging was allowed, that session only answers transcript reads from Louie's trusted devices.
  My read of it stopped after the last 36 minutes of run 2. I did not work around it.

## 2. What the playtests taught us

### The two runs side by side

| | Run 1 | Run 2 |
|---|---|---|
| When (UTC) | 12-11 22:19 to 12-12 08:36 (10 h 17 min, about 2 h of it a usage pause) | 12-12 15:19 to 22:08 (6 h 49 min) |
| Start | `kanto-done.sav`: a debug "Kanto done" save (player DEBUG) loaded into the release ROM, outside the player's house for the Summons | the same save |
| Game build | `609d52c` | `7e6228a` (EXP. SHARE for the Red Scale), then `5a927b6` (Vince) from leg 30 |
| Stolen team | CHARIZARD "BLAZE" 74, LAPRAS 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66 | the same |
| Starter | Cyndaquil | Cyndaquil |
| Johto team at the end | Typhlosion, Graveler, Weepinbell, Quagsire, Kadabra, Jynx | Typhlosion, Furret, Butterfree, Piloswine, Nidoking, Kingler |
| Legs (one Haiku tester each) | 36 | 45 |
| Rare Candies fed by the supervisor | 118 (80 after Clair, 38 before Silver) | 96 (67 at Clair, 24 at the League, 5 by a tester) |
| Ended | Reclamation won, **by the supervisor** | stopped at Karen (5 losses); Silver never reached |

Party levels at the same points (from `checkpoints.tsv`):

| Point | Run 1 | Run 2 |
|---|---|---|
| 4 badges | 37 / 33 / 24 / 15 / 14 / 8 | 40 / 32 / 29 / 19 / 13 / 5 |
| 7 badges | 56 / 38 / 31 / 20 / 18 / 8 | 54 / 42 / 35 / 31 / 31 / 27 |
| At Clair, after the candies | 63 / 52 / 50 / 46 / 45 / 45 (80 candies) | 58 / 53 / 53 / 53 / 53 / 53 (67 candies) |
| Before Karen | 67 / 53 / 52 / 50 / 47 / 46 | 61 to 69 (after 24 more candies) |

### Who did what

- **Coverage of Kanto: none.** Neither run played Kanto. Both cover the Summons, the Send-off, the Theft and Johto.
- **The ending was not seen by a blind player.** In run 1 Haiku testers beat Karen, then lost to Silver at
  least 5 times (the notes record 5; a sixth is only a heading). The supervisor then fed 38 candies and
  **played Silver, the Hall of Fame, the hideout and Executive Max itself.** Run 2 never got there. The only
  recorded reaction to the refusals is the supervisor's ("the best moment of the game"). Louie's own play is
  the only human evidence.
- **The testers were not blind.** Their briefs carried enemy teams, moves and held items, routes, puzzle
  solutions and the Ice Path pushes, looked up in the source. They were allowed to read the source when
  stuck. The helper shows a map of the area, every trainer's sight range, and type effectiveness.
- **Helper commands decided a lot.** `goto`/`travel` plan routes, `auto`/`auto best` pick moves, `run` flees.
  How often is only in the transcripts.

### Corrections to earlier claims

| Claim | What the record shows |
|---|---|
| "Haiku attacked a Levitate Koffing with Ground moves eight times" | One `auto` call repeated Mud Shot for 8 turns. The tester reported it as a helper defect (run 2 notes, line 561). Not eight decisions. |
| "Vince walked into the gap" | He stood on it from the start: (8,57) is the one cell joining the ladder's part of the cave to the rest. Checked here. Mikey is the one who walks. |
| "Route 38 is blocked" (leg 7) | The supervisor corrected it: `goto` does not plan through doors. Helper, not game. |
| "The Route 27 freeze may be the helper" | It is the game: the roaming beasts' move on a map change can loop for ever. Reproduced and fixed here (section 3). |
| "Graveler at 21 HP when BLAZE refused" | Not in the notes. The save after the battle has Graveler at 159/159, Jynx at 94/174 and the other four fainted. |
| "Silver's levels are right" | Unsupported either way: no tester beat him, and the supervisor beat him with five Pokémon at 66 against his 59 to 63. |
| "The EXP. SHARE didn't fix the curve" | Fair, but the runs cannot say more: different teams, 95 wild battles of grinding in run 2, different candy. At 7 badges run 2's bench was 27 to 42 against run 1's 8 to 38. |

### The level gap is real, and it is arithmetic

`tools/exp_budget.py` (new, runs in a second) sums the experience of every trainer battle before each
point and turns it into a level. Wild battles are not counted.

| Up to | Boss levels | Level if that EXP is split over 6 | over 3 | on 1 |
|---|---|---|---|---|
| Morty | 25 to 29 | 24 | 30 | 44 |
| Chuck and Jasmine | 37 to 42 | 30 | 38 | 55 |
| Pryce | 42 to 45 | 34 | 43 | 61 |
| Clair | 50 to 53 | 41 | 51 | 74 |
| The League | 54 to 63 | 44 | 55 | 80 |

So on trainer battles alone a team of six arrives about 10 levels under every boss from Chuck on, a team
of three arrives level, and one Pokémon runs far ahead. Both runs show exactly that shape (one carry at 56
to 63, a bench in the 30s). This does not depend on Haiku's skill. The cause: levels were raised by a flat
offset over Crystal (ADR 0004), experience earned grows with level, but experience needed grows with its cube.

### What worked, in the testers' and supervisor's words

- The opening: Max taking the whole party. Gold as a rival who plays a plan.
- The refusals in the Reclamation ("LAPRAS ignored MAX's order", "BLAZE remembers who it fights for!").
- Fights the type chart settles (Typhlosion through Dori; Sleep Powder then Silver Wind against Will).
- Raising a level-13 Sentret into a useful Furret with the EXP. SHARE.
- Tedious: the walk back after a loss (Cherrygrove to Victory Road), the League with no heal after Will's
  door, grinding, the PC.

### Still unknown

- Whether a person who has not read the code understands the refusals, and what they feel.
- Whether a competent player needs candy at all: every boss count is inflated by battle mistakes.
- Anything about Kanto, and about the transition for a team other than the debug one.

## 3. What landed

Game repo `LouiOuigie/pokefirered-tbd`, branch `main`, now at `d0aefb200`. Project repo main pins it.

| Game commit | What | Evidence |
|---|---|---|
| `4bf7d8351` | Vince off the one-cell link (cherry-pick of `5a927b6`) | Old build: after the battle the player cannot leave (8,56). New: battle from east and from west, ladder and back. `victory-road-vince.txt` |
| `011a4c3db` | PC deposit opens on the current box (cherry-pick of `0829dab`) | Old build: A at the offered box put the Pokémon in sealed box 0. New: BOX2, visible in WITHDRAW, comes back. `pc-deposit-lockout.txt` on the `reclamation` start, which has a real sealed box |
| `fbd3b367b` | Mikey, Megan, Oscar: sight 1 | Mikey's block reproduced on the old build; `route30-mikey.txt`. Megan and Oscar by the lint rule only |
| `5e0b0672f` | Four step triggers that froze the game (Burned Tower three, Route 42 one) | All four froze on the old build; `burned-tower-revisit.txt`. This is Louie's Burned Tower bug |
| `e13e51043` | Whiteout money priced by Johto badges during the Lockout | Level 12 lead: 96 with no Johto badge, 192 with one, 1440 outside the Lockout; `whiteout-money.txt` |
| `d0aefb200` | The roaming beasts' endless draw | Old build: Route 29, New Bark, surf east with a beast on Route 46 gives the playtest's frozen state exactly ("Route27 (26,8)"). New: crosses. `roamer-dead-end.txt` |

**The EXP. SHARE experiment (`7e6228a`) is not on main.** It stays on `claude/intelligent-babbage-jzjqcn`.

Project repo `LouiOuigie/PokemonTBD`, `main`:
- `22d0494` pin, generators, the lint rule for trainers on the only way through. Closes #72.
- `325ab0b` the PC scenario. Closes #74.
- `c8d3473` merge of the helper branch (tip `bd82b26`, the revision both runs used). One change in the merge:
  the one-call-at-a-time lock moved from the `p` wrapper (`flock`, Linux only) into `tools/play.py`, so it runs on macOS.
- `992af0a` the lint rule for step triggers that freeze, scenario. Refs #70.
- `807df9b` whiteout scenario. Closes #75.
- `2b4cff8` merge of this evidence folder.
- `4e63960` roamer scenario. Closes #71, refs #73.

Two new checks in `tools/tbd.py lint`, both run over all 625 maps with no false alarm on FireRed's own:
- a trainer who stands on, or can walk along their sight line onto, the only cell between two exits;
- a step trigger with a path that ends without `lock`, a release, moving the player or changing its variable.

Helper smoke test on macOS (checked here): `look`, `goto` to a trainer, `text`, `b`, `fight`, `auto`, `save`,
resume in a new call, two calls at once on one session (the second waits), an unknown command and an
unreachable `goto` (both stop the batch and keep the session).

**Still open**
- #70: the freeze is fixed. Open question for Louie: the ladder lets the player reach the beasts, and so open
  Morty's Gym, without battling Silver.
- #73 is closed: the leg 9 save shows the same hang, with a beast on Route 43 (see the table below).
- #72 is closed: Vince, Mikey and every other standing trainer in the game are covered. Trainers who wander
  are not checked (there are none on a one-cell passage that I know of).
- PC: nothing known. Manual box choice, the box a caught Pokémon goes to and the box list already skipped
  sealed boxes; the default was the only way in.

**The roamer bug, confirmed from the cloud's four frozen saves** (raw reads by the cloud session, on the
builds that made them):

| Save | Player's last three maps | Beasts on | Matches |
|---|---|---|---|
| leg 33, Route 27 | Route 27, New Bark Town, Route 29 | Route 46, Route 30 | Route 46's one neighbour is Route 29 |
| leg 34, Route 27 | Route 27, New Bark Town, Route 29 | Route 46, Route 46 | the same |
| leg 36, Route 27 | Route 27, New Bark Town, Route 29 | Route 36, Route 46 | the same |
| leg 9, Route 38 | Route 38, Ecruteak City, Route 42 | Route 43, Route 37 | Route 43's one neighbour is Route 42 |
| control (crossed) | Route 27, New Bark Town, Cherrygrove Center (a warp) | Route 38, Route 36 | no beast on a one-neighbour route |

**For Max:** build from project `main` at `4e63960` or later. Nothing on main depends on cloud-only files.
The Linux emulator build is **not** fixed: `tools/tbd.py` still passes `-framework CoreFoundation` and
Homebrew paths (around line 1355); the cloud session worked around it by hand and did not commit it.

## 4. Performance handoff for Max (#77)

**Measured** (cloud container, `timing-replay.md`):

| | Seconds |
|---|---|
| Fixed cost of one helper call (uv, Python, load state, save state) | 0.31 to 0.38 |
| `look`, `text`, `bag`, `b` inside a call | about 0.02 |
| `goto` 5 to 10 tiles | about 0.25 |
| `fight` (one whole turn with its text) | about 1.7 |
| A tester's average tool call, legs 37 to 45 | 2.7 to 4.2 |

Per leg, legs 37 to 45: 115 to 207 tool calls, 3.0 to 10.8 minutes, 113k to 220k tokens. Run 2 as a whole:
45 legs in 6 h 49 min, about 9 minutes a leg with the supervisor's gaps of a minute or so inside that.

**What follows.** The helper is about a tenth of a non-battle call and about half of a `fight` call; the
rest is the model's turn. A persistent emulator process would save at most the 0.3 s fixed cost, about 9%.
It is not worth building. A 2x gain has to come from fewer model turns or from running legs side by side.

**Where the turns went** (from the notes, not counted from transcripts): repeated boss attempts (Clair 11,
Gold 7, the League 3 times at about 150 calls each, Karen 5) and grinding (leg 7: about 190 of 225 calls).
The PC cost about 60 calls three times, about 3% of a run.

**First thing to try:** run independent scenario legs in parallel from checkpoints (each session has its own
state and lock; I checked two calls on one session queue correctly). Three at once is 3x wall clock with no
change to the helper. **Second:** a stop rule for the supervisor (three losses, then checkpoint and report)
instead of 11 attempts.

**Benchmark:** the League leg from `ckpt-r2-leg45` (157 calls, 7.0 min, 183k tokens as run), and the cloud's
30-command replay. Both checkpoints are in `bench/` and the replay runs outside the cloud: checked here on a
build of game `5a927b6` (fixed cost about 0.24 s a call on this Mac against 0.31 s in the cloud; `bench/README.md`).

**Unknown:** per-leg times before leg 37, the exact usage pause, the split of calls by kind.

## 5. Issue by issue

Five steps, in order: **Q** question the requirement, **D** delete, **S** simplify, **A** accelerate, **Au** automate.
Owner L = Louie and this session, M = Max.

### Done or nearly done

| # | Decision | Notes |
|---|---|---|
| 70 Burned Tower | **Fixed; one design question left** | Q real, human-found. S the trigger now releases. Au lint rule added. Louie: close the ladder route before Silver, or leave it? |
| 71 Route 27 freeze | **Done** | Q real, in the game (roamer). Au `roamer-dead-end.txt`. |
| 72 Trainers blocking | **Done** | Q real. S sight 1 instead of moving people. Au lint rule; it found two the playtests had not. |
| 73 Route 38 freeze | **Done** | Q one report, no tile. D the same roamer bug: the save shows a beast on Route 43, whose one neighbour is Route 42, the map the tester was on two changes before. |
| 74 Sealed PC boxes | **Done** | Checked in the emulator, which the original fix never was. |
| 75 Whiteout money | **Done** | Q real: level x 120 from the first Johto battle. S one condition. |
| 90 "Three years ago" | **Nearly done** | Two lines found and reworded (Radio Tower 2F grunt, Violet City Center woman); waiting in my uncommitted notes batch for Louie's wording. Oak's "three years ago" on Route 35 is about the Pokédex and stays. No audit needed beyond that search. |

### Keep, but change

| # | Decision | Five steps |
|---|---|---|
| 69 Keep both teams | **Change the method.** P1, L | Q the goal is right ("which six, and why"). D drop "trace through playthroughs": `exp_budget.py` already shows a team of six is about 10 levels short from Chuck on. S pick one lever and recompute in a second: more trainer EXP during the Lockout, or an EXP. SHARE that feeds the whole party, or the EXP. SHARE at Goldenrod. A the tool, then one human stretch (Morty to Jasmine). Au none. |
| 84 Late balance | **Combine into #69, keep two concrete items.** P2, L | Q three observations from two candy-fed runs. D Dori and Karen tuning until #69 moves levels. S keep: a heal before Gold (Route 26's heal house is far), and whether the League should heal between rooms (FireRed's does not either). |
| 86 Theft inventory and fishing | **Split.** L | Inventory: Q code already keeps Key Items and takes every TM and HM (`TheftTakeEverything`); matches the agreement. D close that half. Fishing: Q real and worse than reported: the Super Rod is kept from Kanto and gives level 50 at Olivine, 54 on Routes 40 and 41, **60 on Routes 42 and 43 and at the Lake of Rage**. S one rule in the encounter generator (Super Rod at the area's level, not Good Rod + 20). Louie decides the rule. |
| 67 Foreshadowing | **Keep, choose one.** P1, L | Q the ending already lands for the one reader who saw it; a hint is optional. D the Radio Tower version (third telling of one beat) and the "order to attack the trainer" (it changes who Max is). S the Mahogany research note alone: optional, cheap, works for any party size. A read it in place. |
| 87 Species names for Max | **Keep, after checking what the text does now.** P2, L | Q nobody has said what Max's lines print today. A one emulator run with a nicknamed ace. Combine with #67's bullet. |
| 30 Max's encounters as one story | **Keep as the umbrella.** L | S play the four debug starts in order once #67 is chosen. No tooling. |
| 59 Reclamation check | **Keep the original three bullets; drop the widened list.** P1, M | Q real, best-evidenced. Note: `reclamation.txt` was already changed to end with `win`, and `reclamation-giovanni.txt` passes today (Lockout cleared, money 52048; the header's expected figure has not been checked against it). S make the scenario exit non-zero on a wrong end state. |
| 76 Linux | **Keep, small.** P1, M | S two conditionals around line 1355 of `tools/tbd.py`. A build `tbd-emu` in a clean container. |
| 78 `tbd.py play` | **Shrink to a rename.** P2, M | Q the helper is on main and works; the lock is portable now. D "agree dispatch first". S register `play` as a subcommand that calls `tools/play.py`; delete `p`. |
| 79 Battle commands | **Change.** P1, M | Q `auto` repeating a useless move is real. D do not remove `auto` outright: every turn becomes a model turn and runs get slower. S stop on "no effect", on a changed foe, on a status that blocks acting, and when a hit would have fainted the user; show abilities once seen. |
| 88 Navigation, PC, shop | **Split by cost.** P2, M | Keep: `buy` verifying the item under the cursor (wrong item bought twice), names after level-up, `text` looping to the question. Defer the PC helper (3% of a run). |
| 80 Blind and accelerated modes | **Keep as half a page.** P1, M with L | Q needed: the runs mixed both and the reports read as blind. S two fixed briefs in `docs/`, and a rule: three losses, then stop and report. |
| 68 Test tiers | **Shrink.** P2, M | D the proposal document. S `tools/tbd.py lint` (its two new rules found seven real defects, five of them unknown before) plus the C tests are the per-commit tier; scenarios stay on demand. A measured on this Mac: `lint` on the changed maps 4 s, `lint all` 9 s, the C tests under 1 s. So lint on changed maps plus the tests fits the 10 seconds; `lint all` alone nearly fills it. |

### Defer or drop

| # | Decision | Why |
|---|---|---|
| 81 Scenario runner | **Drop as a build.** | The debug starts and checkpoints are the scenario runner. What is missing is the brief (#80). |
| 82 Reclamation matrix | **Change to a pilot of 3, by hand.** P1, L | 30 cells answer a question nobody has asked yet. First: one person who has not read the code plays the `reclamation` start and says what they think happened. Then at most three contrasting teams. #81 does not block this. |
| 89 Statistics | **Defer.** | `checkpoints.tsv` already is the comparison. Revisit after a second set of runs. |
| 77 Profiling | **Close: the baseline is published and runnable.** M | The measurement exists (section 4). Remaining work is the parallel-legs change, which is its own small issue. |
| 85 Puzzle fidelity | **Drop as an audit.** | The issue itself doubts there is a game problem. Keep one item: nothing in Johto warns that no early Pokémon learns Waterfall before Tohjo Falls. |
| 83 Chuck's boulders | **Investigate for 10 minutes, likely close.** L | The boulders reset on leaving the room (run 1 solved it after re-entering). A failed attempt, not a trap, unless the player cannot walk out; that is the one thing to check. |
| 55 Badge display | **Needs a description.** | Empty body. Ask Max what he saw. |
| 61 Unfinished-place tile | **Drop.** | Solves a problem from a week ago; the map checker covers real gaps. |
| 27, 28, 29, 31 | Leave as they are. | #29's unanswered question (does a blind player read the refusal) is the pilot under #82. |

### Gaps the issues missed

- Louie's notes of 12-13 hold about 25 items with no issue: Route 40's trainers appearing a step late,
  Chuck's wife's lines the wrong way round, VS Seeker rematches fielding weaker teams and another sprite,
  the Dark Cave, trades, Larvitar, Goldenrod's stock, the other starters.
- **A conflict to settle:** those notes say "all key items should be taken"; the brief says you agreed to
  keep them. The game keeps them.
- No issue covers preserving the cloud checkpoints.

## 6. Revised plan

Nothing here blocks anything else except where said.

**Now, Louie and this session**
1. Decide: the Burned Tower ladder (#70), key items, the Super Rod rule, which foreshadowing (#67).
2. #69: choose the experience lever with `exp_budget.py`, change it, play Morty to Jasmine.
3. The notes batch already written (evolutions, Whitney, TM01 text, two Rocket lines), then the bugs in the notes.
4. One person who has not read the code plays the Reclamation (#82 pilot).

**Now, Max**
- #76 Linux build of the emulator. #59 make the Reclamation scenario fail loudly. #68 time `lint all` plus tests.
- Both briefs for #80.

**Next for Max (the benchmark is in `bench/`)**
- Parallel legs (the one change worth making for speed), then #79's stop rules and #88's `buy` check, each
  measured on the leg 45 workload.

**Only then**
- Another automated run, blind brief, three-loss stop rule, starting from a different starter and team.
  A Kanto run is a separate, human, job: no automated evidence exists for it and none is cheap.
