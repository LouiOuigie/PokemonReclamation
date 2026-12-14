# Benchmark checkpoints (issue #77)

These are three save states and the start save, kept so the timing baseline can be re-run after the playtest container is gone. Each folder has `state.ss` (an mGBA save state, 516 KB) and `session.json`.

| Folder | What it is | Game build it was made on |
|---|---|---|
| `ckpt-r2-leg45` | Indigo Plateau Center (13,12), run 2. This is where the League attempts began and where leg 45 started (157 tool calls, 7.0 min, 182,826 tokens). It is the overworld half of the 30-command replay. | `5a927b6`. In the playtest this was `rom-run2.gba`, sha1 `77afc79802e7e874aa7f895b9a51324a3ebfd61a` |
| `ckpt-r2-l43-karen-2-stopped` | Karen's room, mid-battle: Butterfree 61 against a sleeping Umbreon 57. The battle half of the replay. | `5a927b6` (same ROM) |
| `ckpt-00-summons` | Oak's lab at the Summons, Kanto finished. Run 2 started here. | `7e6228a` (release build, the EXP. SHARE experiment). Run 1's own `ckpt-00-summons` (Pallet Town, 12-11) was on `609d52c` and is not included. |
| `kanto-done.sav` | The 128 KB battery save at Kanto's end. Every checkpoint's `session.json` points at it. Once a state is loaded, the battery save no longer matters. | |

A save state holds the whole machine, including return addresses into the code. So **load each state on the build it was made on**, a release ROM built with `tools/tbd.py build`. A build where only map data changed would probably work too, but that has not been checked.

## Opening a checkpoint as a session

Run these from the project root, with `pokeTBD/pokefirered.gba` built at the commit in the table. `session.json` gives the ROM and the battery save as paths relative to the project root.

```bash
mkdir -p .tbd/emu/bench
cp docs/playtest-2026-12/bench/ckpt-r2-leg45/* .tbd/emu/bench/
uv run --quiet --script tools/tbd.py py tools/play.py bench state look
```

## The replay

`timing30.sh` is the exact script behind `../timing-replay-30.tsv`. It copies the two checkpoints from `.tbd/playthrough/` (the playtest container's layout). To run it elsewhere, change the `cp .tbd/playthrough/$2/...` line in `reset()` to `cp docs/playtest-2026-12/bench/$2/...`. It runs two passes:

- **Pass 1:** each of the 30 commands as its own `./p` call. These are 24 overworld commands from `ckpt-r2-leg45` and 6 battle commands from `ckpt-r2-l43-karen-2-stopped`.
- **Pass 2:** the same commands as one call per checkpoint.

Results on 2026-12-14, in the cloud container:

| Set | Separate calls | One call |
|---|---|---|
| Overworld, 24 commands | 8.81 s | 1.75 s |
| Battle, 6 commands | 5.35 s | 3.76 s |

That gives a fixed cost of about 0.31 s per call. The cost per command is about 0.02 s for `look`, `text`, `bag` and `b`, about 0.25 s for `goto`, and about 1.7 s for `fight`. `../timing-replay.md` has the details.
