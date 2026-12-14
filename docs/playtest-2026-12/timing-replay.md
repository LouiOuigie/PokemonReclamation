# Command timing, matched replay (2026-12-14)

Each line below is one `./p` call (`tbd.py py tools/play.py tm ...`), timed with `date` in this cloud container. Every call starts from `ckpt-r2-leg45` (the Indigo Plateau Center, where the run 2 Elite Four attempts began), copied into a session called `tm`. One call starts Python, loads the emulator's save state, runs the commands, and writes the state back. The script is at the bottom; the raw numbers are in `timing-replay.tsv`.

| Call | Commands | Seconds per call (runs) | About per command |
|---|---|---|---|
| `state` alone (startup, load, save) | 1 | 0.55, 0.40, 0.37, 0.39, 0.37 | **~0.38 s fixed cost per call** (the first run was cold) |
| 10 × `state` | 10 | 0.95, 0.79, 0.81 | ~0.04 s |
| 10 × `frames 60` | 10 | 0.81, 0.79, 0.84 | ~0.045 s (600 frames, 10 s of game time) |
| 5 × `look` | 5 | 0.32, 0.32, 0.33 | below the noise |
| 10 one-tile walks | 10 | 0.80, 0.80, 0.83 | ~0.045 s |
| `goto 3 12`, `goto 13 12` (10 tiles each way) | 2 | 0.83, 0.80, 0.83 | ~0.22 s per goto |
| 5 × `shot` | 5 | 0.33, 0.36, 0.38 | below the noise |
| `tbd.py emu state` (no play.py) | 1 | 0.35 | |

**Observed:** a `./p` call costs about 0.4 s plus a few hundredths of a second per command, so the emulator and tools are fast. Run 2's last legs averaged 2.7–4.2 s per tester tool call (leg 45: 157 calls in 7.0 min; leg 41: 160 calls in 10.8 min).

**Inferred, not measured:** so more than 85 % of a leg's time is the model's own turn time, not the tools. Speeding up legs means fewer calls (better helpers, such as a PC helper and an answer to the switch question), not faster commands.

**Not covered:** battles. A `fight` call waits for the battle text, which these numbers don't include. The machine was idle during the replay; under the real run, the supervisor's commands sometimes ran at the same time as the tester's.

```bash
#!/bin/bash
# Seconds per ./p call and per command kind, from one fixed checkpoint (ckpt-r2-leg45, Indigo Center).
cd /home/user/PokemonTBD
reset() { rm --recursive --force .tbd/emu/tm; mkdir --parents .tbd/emu/tm; cp .tbd/playthrough/ckpt-r2-leg45/{state.ss,session.json} .tbd/emu/tm/; }
t() { local s=$(date +%s.%N); uv run --quiet --script tools/tbd.py py tools/play.py tm "$@" > /dev/null 2>&1; echo "$(date +%s.%N) - $s" | bc; }
reset
echo "kind	calls	cmds_per_call	seconds_each_call"
for k in 1 2 3 4 5; do echo "one 'state' (startup+load+save)	1	1	$(t state)"; done
for k in 1 2 3; do echo "10x state in one call	1	10	$(t state state state state state state state state state state)"; done
for k in 1 2 3; do echo "10x frames 60 in one call	1	10	$(t 'frames 60' 'frames 60' 'frames 60' 'frames 60' 'frames 60' 'frames 60' 'frames 60' 'frames 60' 'frames 60' 'frames 60')"; done
for k in 1 2 3; do echo "5x look in one call	1	5	$(t look look look look look)"; done
for k in 1 2 3; do echo "10 one-tile walks in one call	1	10	$(t 'walk LEFT 1' 'walk RIGHT 1' 'walk LEFT 1' 'walk RIGHT 1' 'walk LEFT 1' 'walk RIGHT 1' 'walk LEFT 1' 'walk RIGHT 1' 'walk LEFT 1' 'walk RIGHT 1')"; done
for k in 1 2 3; do echo "goto across the room and back	1	2	$(t 'goto 3 12' 'goto 13 12')"; done
for k in 1 2 3; do echo "5x shot in one call	1	5	$(t shot shot shot shot shot)"; done
s=$(date +%s.%N); timeout 60 uv run --quiet --script tools/tbd.py emu state tm > /dev/null 2>&1; echo "tbd.py emu state (no play.py)	1	1	$(echo "$(date +%s.%N) - $s" | bc)"
rm --recursive --force .tbd/emu/tm
```
