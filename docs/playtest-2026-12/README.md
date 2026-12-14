# Two Haiku playthroughs, December 2026 (evidence)

Two supervised playthroughs of the Johto part, from Oak's Summons (Kanto finished) onward:

- **Run 1**: the release game as it was, with the Red Scale. Ran 2026-12-11 22:12 to 2026-12-12 08:36 UTC (`ckpt-reclamation-done`); the summary to the user came later.
- **Run 2**: the same, but the Red Gyarados leaves an EXP. SHARE instead of the Red Scale. Ran 2026-12-12 15:19 to 22:08 UTC. It stopped at the Elite Four.

A Haiku subagent (the "tester") played each leg in the background. The supervisor (the session's main model) wrote each leg's brief, read its report, checked claims in the source or in memory, and sometimes stepped in.

## Files here

| File | What it is |
|---|---|
| `run1-notes.md`, `run2-notes.md` | The testers' running notes: Levels lines, Progress, Bugs, Friction and Fun per leg. Lines starting `(Supervisor` or `**Supervisor` are the supervisor's checks, corrections and interventions. |
| `run1-BRIEF.md`, `run2-BRIEF.md` | The standing tester brief: the `./p` wrapper, rules, how to record Levels and checkpoints. |
| `timing-replay.md` | Seconds per `./p` call and per command kind, timed from one checkpoint. |
| `checkpoints.tsv` | One line per saved checkpoint (both runs): name, save time (UTC), ROM file, map and position, badges, party levels, size on disk. |

These are **not** here:
- The per-leg final reports and the exact brief sent to each leg. They exist only in this session's transcripts, which a permission check stopped me from reading for this handoff. The leg reports were also summarized into the notes and into the supervisor's replies.
- Per-leg timing. See "Timing" below.

## Build revisions

| What | Project (PokemonTBD) | Game (pokefirered-tbd) |
|---|---|---|
| Run 1, all legs | `claude/intelligent-babbage-jzjqcn`, `tools/play.py` changing between legs (all committed) | `609d52c` (release ROM `pokeTBD/pokefirered.gba`, built from it) |
| Run 2, legs 1–29 | same branch | `7e6228a` (EXP. SHARE experiment) |
| Run 2, legs 30–45 | same branch | `5a927b6` (Vince fix). From leg 33 the play session is pinned to `.tbd/playthrough/rom-run2.gba`, a copy of that build (sha1 `77afc798…`). |
| PC deposit fix | | `0829dab`. Never played by a tester. The current `pokeTBD/pokefirered.gba` (sha1 `980f6d93…`) and `roms/pokefirered-debug-summons.gba` are this build. |

Saves don't record which ROM made them. A checkpoint whose `session.json` names `pokeTBD/pokefirered.gba` loads into whatever that file is now (today: `0829dab`). For all checkpoints made before 12-12 20:14 UTC, that is a newer build than the one that made them. The save state holds the RAM, so the party and position read back correctly, but map scripts come from the new ROM.

## Reproduce

All of these run in the project root:

```bash
# one-time: the headless emulator (mGBA 0.10.5 source in mgba-src/, git-ignored)
git clone --depth 1 --branch 0.10.5 https://github.com/mgba-emu/mgba mgba-src
uv run --quiet --script tools/tbd.py emu build
# the release ROM at a given game commit
uv run --quiet --script tools/tbd.py build --quiet
# open any checkpoint as a session and drive it
cp -r .tbd/playthrough/ckpt-r2-leg45 .tbd/emu/play
uv run --quiet --script tools/tbd.py py tools/play.py play "state" "look"
```

`./p` in the briefs is a wrapper for that last line. The start save is `.tbd/playthrough/kanto-done.sav`, at Kanto's end; checkpoint `ckpt-00-summons` was made from it.

## Where the bulky evidence lives

All of this is inside this cloud container only. None of it is in Git, and it disappears when the container is reclaimed.

| Path | Size | Contents |
|---|---|---|
| `.tbd/playthrough-run1/` | 609 MB | Run 1: 66 checkpoints, notes, brief |
| `.tbd/playthrough/` | 991 MB | Run 2: 155 checkpoints, notes, brief, `rom-run2.gba` and `.sym` (21 MB), `kanto-done.sav` |
| `.tbd/emu/` | 33 MB | Live sessions (`play`, scratch `t1`, `t2`) |
| Session transcripts (supervisor and each subagent) | 168 MB | Under `~/.claude/projects/` in the container |

Each checkpoint is about 9–11 MB, but nearly all of that is the `shots/` screenshots. The part needed to resume is `state.ss` (516 KB) plus `session.json`, so about 0.5 MB per checkpoint and about 110 MB for all 221. No checkpoint holds a battery `.sav` of its own; they all point at `kanto-done.sav`.

## Who decided what

- **Testers.** Haiku played every leg, through `./p` commands. Many of those commands decide for the tester:
  - `goto` and `travel` plan the route.
  - `auto` and `auto best` choose battle moves.
  - `run` flees wild battles.
  - `buy`, `lead`, `hold`, `teach` and `learn` drive the menus.

  How often each leg used them is only in the transcripts.
- **Supervisor.** The supervisor briefed the testers with facts looked up in the source. These included gym and League teams, routes, puzzle solutions, and the Ice Path boulder pushes, so the testers often fought with a plan a blind player would not have. Interventions are listed below. The notes record each one with its leg and the checkpoints before and after.

### Run 1

- **Rare Candies:** 80 after leg 25 (Clair), then 38 after leg 36 (Silver). 118 in all.
- **Vince:** his position was patched in memory (legs 28–30), and the patch had to be redone because the map reloads him.
- **Restores:** the session went back to `ckpt-leg22` after leg 23 (the Route 45 one-way pocket), and back to a clean checkpoint at leg 31.
- **Supervisor played:**
  - **Champion Silver and Executive Max were played by the supervisor, not by a tester** (notes, "Supervisor, legs 36-37"). That was after the 38-candy round, with all five at 66. Silver was won on that attempt; Max was won on the first try.
  - The Hall of Fame and the Reclamation ending were also played by the supervisor. **No blind tester saw the ending in run 1.**

### Run 2

- **Rare Candies:**
  - 37 after leg 22 and 30 after leg 24 (Clair).
  - 24 after leg 41 (League), bringing the bench from 53–57 to 61.
  - The tester itself used 5 leftover candies in leg 35 (Gold), and disclosed it.
  - 96 in all.
- **Memory edits:**
  - Vince's template position (legs 28–29, before the source fix).
  - The sealed-box recovery (leg 32: Goldeen, Butterfree and Pidgeotto copied out of sealed box 0 into box 1).
  - `currentBox` set for the PC by hand (leg 39).
  - Shop money in a scratch copy only, not in the play session.
- **Teleports (`warp`):** to New Bark (19,8) during the Route 27 freeze work; to Route 26 (15,58) after leg 37.
- **Restores:**
  - `ckpt-before-clair-5` after leg 23 (a wrong route correction in my own brief).
  - The leg 33, 34 and 36 Route 27 freezes.
  - `ckpt-r2-leg35`, in front of Gold, after leg 36.
  - `ckpt-r2-l43-before-karen` for the leg 44 Karen retries, treated as a player's in-League save.
- **Menus done by hand:** the PC withdrawals of Goldeen (leg 27) and Butterfree (leg 39). The Route 27 crossing from New Bark was also done by the supervisor (before leg 35).
- **Map fixes and changed ROMs:**
  - Vince, `5a927b6`, after leg 29. Play continued on the rebuilt ROM.
  - PC deposit, `0829dab`. Not played.
- **Not reached:** Karen beat every attempt, so the Champion, the Hall of Fame and the Reclamation were never played in run 2. No scene was skipped.

## Corrections to the supervisor's replies

- In run 1, Silver, Max and the ending were the supervisor's play, not a tester's. If the run-1 summary read as though a tester finished the game, it was wrong.
- **Run-2 report:**
  - The Clair candy rounds were "37, then 30" (correct). The total was 96 candies, not 91: I did not add in the tester's own 5.
  - "Andrew 1 of 2" in the League row should read: run 2, Andrew won; run 3, Andrew lost. That is the third League run, leg 45.
- **Leg 36 tester:**
  - Reported Gold with Graveler; his Victory Road team has Pidgeot, not Graveler (source).
  - Claimed Gold's team changes per attempt. It does not.
- **Leg 38 tester:**
  - Reported no PC at the Indigo Plateau; there is one at (17,9).
  - Reported that `buy REVIVE 2` bought Ultra Balls. A supervisor re-test bought Revives correctly. Leg 45 hit the same symptom with MAX_POTION, so this looks like an intermittent tool bug in `buy`, not a game bug.
- **Leg 40 tester:** said Will and Dori stay beaten after a loss. Wrong: a loss resets the League (leg 41).

## Timing

What is known without the transcripts:

- **Usage lines (seen directly):** the task-notification usage lines the supervisor saw for run 2's last legs.

  | Leg | Tokens | Tool calls | Minutes |
  |---|---|---|---|
  | 37 | 178,297 | 121 | 6.8 |
  | 38 | 219,878 | 158 | 9.4 |
  | 39 | 112,561 | 74 | 3.0 |
  | 40 | 210,401 | 150 | 9.4 |
  | 41 | 214,514 | 160 | 10.8 |
  | 42 | 196,110 | 207 | 8.9 |
  | 43 | 177,668 | 157 | 8.1 |
  | 44 | 184,968 | 115 | 9.0 |
  | 45 | 182,826 | 157 | 7.0 |

- **Run boundaries (estimated from checkpoint times):**
  - Run 1: first checkpoint 12-11 22:19, `ckpt-reclamation-done` 12-12 08:36 UTC.
  - Run 2: first checkpoint 12-12 15:19, last 22:08 UTC.
- **Unknown here:**
  - per-leg times for the earlier legs;
  - the usage-limit pause (during run 1; its exact times are in the transcript);
  - supervisor time between legs;
  - per-command time.

  A matched replay of mixed commands from one checkpoint is in `timing-replay.md`. Result: about 0.4 s per `./p` call plus about 0.05 s per command, so nearly all of a leg's time is model turn time.

## Run 1's ending: who did what, and the save afterwards

All of this comes from `run1-notes.md` (legs 33–37), the checkpoints, and a fresh read of `ckpt-reclamation-done`.

- **Karen: Haiku testers.**
  - Leg 33 lost twice and reset to `ckpt-before-karen` (Andrew's room, Andrew beaten).
  - Leg 34 beat her, then lost to Silver.
  - The resets reloaded a checkpoint before Karen, the same treatment as run 2's leg 44.
  - The testers chose moves themselves, or with `auto best`.
- **Silver: Haiku testers lost at least 5 times**, mostly to Swampert:
  - leg 34: 1;
  - leg 35: 2 recorded (headed "of 6"; the rest are not in the notes);
  - leg 36: attempts 3 and 4, at levels 58–60. Then the **supervisor**:
  - fed 38 Rare Candies (all five non-Typhlosion members to 66);
  - **played Silver itself** and won.

  Its moves, from the notes: Full Restore on Weepinbell; Typhlosion's Flamethrower on Sneasel; Weepinbell's Razor Leaf ×2 on Swampert; Quagsire's Earthquake and Typhlosion on Alakazam; Kadabra's Psychic on Gengar; Typhlosion on Crobat and Magneton.
- **The Hall of Fame, Lance's lead, the walk through the Rocket hideout, and Executive Max: all the supervisor.** No blind tester saw the ending.
- **The Reclamation battle against Max**, from the notes:
  - Max's team: LAPRAS 70, NIDOKING 68, SNORLAX 69, JOLTEON 68, DRAGONITE, and CHARIZARD "BLAZE" 74 as his ace, last. He has 2 Full Restores and a Revive.
  - Won on the first try with Kadabra, Quagsire, Graveler, Jynx and Weepinbell.
  - The stolen Pokémon refuse Max: "SNORLAX hesitated", "LAPRAS ignored MAX's order", "BLAZE remembers who it fights for!". The supervisor called these the best moment of the game.
  - Then the Giovanni scene: he orders Max to return the team and the items.
  - I can't confirm here the detail "Graveler at 21 HP" (presumably from my run-1 summary). The notes don't record HP during that battle, and the save shows Graveler at 159/159 afterwards.
- **The save afterwards (`ckpt-reclamation-done`, 12-12 08:36 UTC):**
  - **Position:** TeamRocketBase_B3F (8,5), facing right, free to move. Money 64228. All 16 badges.
  - **Flags and vars:** FLAG_LOCKOUT_ACTIVE clear; VAR_RECLAMATION_SCENE 3; VAR_KANTO_OPEN 1.
  - **Party, not healed after the battle:**

    | Pokémon | Level | HP | Held item | Moves |
    |---|---|---|---|---|
    | Typhlosion | 69 | 0/214 | Antidote | Flame Wheel, Dig, Aerial Ace, Flamethrower |
    | Graveler | 66 | 159/159 | | Earthquake, Strength, Magnitude, Rock Throw |
    | Weepinbell | 66 | 0/180 | | Vine Whip, Razor Leaf, Cut, Sleep Powder |
    | Quagsire | 66 | 0/214 | | Ice Beam, Earthquake, Waterfall, Surf |
    | Kadabra | 66 | 0/134 | | Psychic, Psybeam, Reflect, Recover |
    | Jynx | 66 | 94/174 | | Double Slap, Ice Punch, Body Slam, Attract |

  - **PC:**
    - BOX1 holds Pidgey, Rattata, Zubat, Rattata, Gastly, and then the returned Stolen Party: BLAZE (Charizard), Lapras, Snorlax, Jolteon, Nidoking, Dragonite.
    - BOX2 starts with Swinub.
    - `currentBox` is 0.
  - **Bag:**
    - Items: Antidote, Super Repel, Awakening ×3, Guard Spec., X Special, Protein, Ice Heal, Full Heal ×5, Paralyze Heal, Iron, PP Up, Nugget, HP Up, Elixir, Max Elixir, Revive ×2, Potion ×5.
    - Key items include the RED SCALE.
    - Poké Balls 8, Great Balls 3, Ultra Balls 10.
    - TM case: HM01/03/04/07/09; TM01, 23, 30, 47.
    - Berry pouch: Oran Berry.
