# Benchmark checkpoints (issue #77)

These are three save states and the start save, kept so the timing baseline can be re-run after the playtest container is gone. Each folder has `state.ss` (an mGBA save state, 516 KB) and `session.json`.

| Folder | What it is | Game build it was made on |
|---|---|---|
| `ckpt-r2-leg45` | Indigo Plateau Center (13,12), run 2. This is where the League attempts began and where leg 45 started (157 tool calls, 7.0 min, 182,826 tokens). It is the overworld half of the 30-command replay. | `5a927b6`. In the playtest this was `rom-run2.gba`, sha1 `77afc79802e7e874aa7f895b9a51324a3ebfd61a` |
| `ckpt-r2-l43-karen-2-stopped` | Karen's room, mid-battle: Butterfree 61 against a sleeping Umbreon 57. The battle half of the replay. | `5a927b6` (same ROM) |
| `ckpt-00-summons` | Oak's lab at the Summons, Kanto finished. Run 2 started here. | `7e6228a` (release build, the EXP. SHARE experiment). Run 1's own `ckpt-00-summons` (Pallet Town, 12-11) was on `609d52c` and is not included. |
| `kanto-done.sav` | **Not in Git** (the repo ignores `*.sav`, so it never left the playtest container). It is not needed: a save state holds the whole machine, and `session.json` here names only the ROM. Checked on 2026-12-13: `ckpt-r2-leg45` opens and plays without it. | |

A save state holds the whole machine, including return addresses into the code. So **load each state on the build it was made on**, a release ROM built with `tools/reclamation.py build`. A build where only map data changed would probably work too, but that has not been checked.

## Opening a checkpoint as a session

Run these from the project root, with `game/pokefirered.gba` built at the commit in the table. `session.json` gives the ROM as a path relative to the project root.

```bash
mkdir -p .reclamation/emu/bench
cp docs/playtest-2026-12/bench/ckpt-r2-leg45/* .reclamation/emu/bench/
uv run --quiet --script tools/reclamation.py py tools/play.py bench state look
```

## The replay

`timing30.sh` times 30 mixed helper commands: 24 in the overworld from `ckpt-r2-leg45` and 6 in a battle
from `ckpt-r2-l43-karen-2-stopped`. Pass 1 runs each command as its own call; pass 2 runs the same commands
as one call per checkpoint. The difference is the fixed cost of a call. It runs from any directory, on macOS
and Linux, and needs `game/pokefirered.gba` built at game commit `5a927b6`:

```bash
# In a disposable clone, build the historical game outside the current source tree.
git worktree add --detach ../bench-game 5a927b617
(cd agbcc && ./install.sh ../../bench-game)
make -C ../bench-game -j8
arm-none-eabi-nm ../bench-game/pokefirered.elf > ../bench-game/pokefirered.sym
cp ../bench-game/pokefirered.{gba,sym} game/
bash docs/playtest-2026-12/bench/timing30.sh
```

| Set | Cloud container, 2026-12-14 | This Mac, 2026-12-13 |
|---|---|---|
| Overworld, 24 separate calls | 8.81 s | 6.37 s |
| Overworld, one call | 1.75 s | 0.90 s |
| Battle, 6 separate calls | 5.35 s | 3.31 s |
| Battle, one call | 3.76 s | 2.07 s |
| Fixed cost per call | about 0.31 s | about 0.24 s |
| One `fight` turn | about 1.7 s | about 1.2 s |

Raw numbers: `../timing-replay-30.tsv` (cloud) and `timing-replay-30-macos.tsv` (this Mac). The Mac's ROM
built from `5a927b6` has a different sha1 from the playtest's `rom-run2.gba` (another toolchain), and the
states still load and play on it.
