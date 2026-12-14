# Per-leg timeline

**Source.**
- A leg's end time is the time of its end-of-leg checkpoint (`ckpt-legN` in run 1, `ckpt-r2-legN` in run 2), taken from `checkpoints.tsv`. The tester made that checkpoint as its last step.
- "Minutes since the previous one" therefore includes the supervisor's time between legs, not only the tester's. It is an upper bound on each leg's own time.
- `duration_ms`, `tool_uses` and `tokens` come from the task-notification usage lines. The supervisor still had these in context only for run 2 legs 37–45. The rest are in the transcripts, which were not read for this handoff, so they say **unknown**.

**Gaps.**
- **Run 1:**
  - Starts at `ckpt-00-summons`, 12-11 22:19.
  - The 124-minute gap before leg 11 (01:06 → 03:10) is most likely the usage-limit pause. The user's message about it came between those times. Inferred, not checked against the transcript.
  - Leg 35 has no end checkpoint; it continued straight into leg 36.
- **Run 2:**
  - Starts at `ckpt-00-summons`, 12-12 15:19.
  - Leg 9 ended in the Route 38 freeze, saved as `ckpt-r2-leg9-glitched` (17:11), not as `ckpt-r2-leg9`.
  - Legs 33, 34 and 39 left no `ckpt-r2-legN`. 33 and 34 froze on Route 27 (20:31, 20:32). Leg 39 stopped at the PC; I copied its state to `ckpt-r2-leg39-pc`.
- **Setup and tool-building:** before run 1's first checkpoint, about 22:12–22:19. The supervisor's `play.py` work between legs is inside the gaps.
- **Overlap:** the supervisor sometimes worked on scratch sessions while a leg ran. The minute counts here don't separate that out.

## Run 1 (Red Scale; release ROM from game 609d52c)

| leg | end-of-leg checkpoint (UTC) | minutes since the previous one | duration_ms | tool_uses | tokens |
|---|---|---|---|---|---|
| 1 | 12-11 22:29 | 10 | unknown | unknown | unknown |
| 2 | 12-11 22:42 | 13 | unknown | unknown | unknown |
| 3 | 12-11 23:05 | 23 | unknown | unknown | unknown |
| 4 | 12-11 23:27 | 22 | unknown | unknown | unknown |
| 5 | 12-11 23:50 | 23 | unknown | unknown | unknown |
| 6 | 12-12 00:02 | 12 | unknown | unknown | unknown |
| 7 | 12-12 00:23 | 21 | unknown | unknown | unknown |
| 8 | 12-12 00:28 | 5 | unknown | unknown | unknown |
| 9 | 12-12 00:58 | 30 | unknown | unknown | unknown |
| 10 | 12-12 01:06 | 8 | unknown | unknown | unknown |
| 11 | 12-12 03:10 | 124 | unknown | unknown | unknown |
| 12 | 12-12 03:30 | 20 | unknown | unknown | unknown |
| 13 | 12-12 03:44 | 14 | unknown | unknown | unknown |
| 14 | 12-12 03:59 | 15 | unknown | unknown | unknown |
| 15 | 12-12 04:07 | 8 | unknown | unknown | unknown |
| 16 | 12-12 04:24 | 17 | unknown | unknown | unknown |
| 17 | 12-12 04:43 | 19 | unknown | unknown | unknown |
| 18 | 12-12 05:02 | 19 | unknown | unknown | unknown |
| 19 | 12-12 05:20 | 18 | unknown | unknown | unknown |
| 20 | 12-12 05:29 | 9 | unknown | unknown | unknown |
| 21 | 12-12 05:41 | 12 | unknown | unknown | unknown |
| 22 | 12-12 05:56 | 15 | unknown | unknown | unknown |
| 23 | 12-12 06:10 | 14 | unknown | unknown | unknown |
| 24 | 12-12 06:20 | 10 | unknown | unknown | unknown |
| 25 | 12-12 06:34 | 14 | unknown | unknown | unknown |
| 26 | 12-12 06:47 | 13 | unknown | unknown | unknown |
| 27 | 12-12 07:03 | 16 | unknown | unknown | unknown |
| 28 | 12-12 07:14 | 11 | unknown | unknown | unknown |
| 29 | 12-12 07:19 | 5 | unknown | unknown | unknown |
| 30 | 12-12 07:26 | 7 | unknown | unknown | unknown |
| 31 | 12-12 07:38 | 12 | unknown | unknown | unknown |
| 32 | 12-12 07:46 | 8 | unknown | unknown | unknown |
| 33 | 12-12 08:01 | 15 | unknown | unknown | unknown |
| 34 | 12-12 08:14 | 13 | unknown | unknown | unknown |
| 35 | unknown (no end checkpoint) | | unknown | unknown | unknown |
| 36 | 12-12 08:28 | 14 | unknown | unknown | unknown |

After leg 36: the supervisor played Silver, the Hall of Fame, the hideout and Max. `ckpt-max-beaten` 08:35, `ckpt-reclamation-done` 08:36.

## Run 2 (EXP. SHARE; game 7e6228a, then 5a927b6 from leg 30)

| leg | end-of-leg checkpoint (UTC) | minutes since the previous one | duration_ms | tool_uses | tokens |
|---|---|---|---|---|---|
| 1 | 12-12 15:29 | 10 | unknown | unknown | unknown |
| 2 | 12-12 15:38 | 9 | unknown | unknown | unknown |
| 3 | 12-12 15:51 | 13 | unknown | unknown | unknown |
| 4 | 12-12 16:10 | 19 | unknown | unknown | unknown |
| 5 | 12-12 16:27 | 17 | unknown | unknown | unknown |
| 6 | 12-12 16:39 | 12 | unknown | unknown | unknown |
| 7 | 12-12 16:54 | 15 | unknown | unknown | unknown |
| 8 | 12-12 17:06 | 12 | unknown | unknown | unknown |
| 9 | unknown (no end checkpoint) | | unknown | unknown | unknown |
| 10 | 12-12 17:25 | 19 | unknown | unknown | unknown |
| 11 | 12-12 17:37 | 12 | unknown | unknown | unknown |
| 12 | 12-12 17:46 | 9 | unknown | unknown | unknown |
| 13 | 12-12 17:53 | 7 | unknown | unknown | unknown |
| 14 | 12-12 18:04 | 11 | unknown | unknown | unknown |
| 15 | 12-12 18:14 | 10 | unknown | unknown | unknown |
| 16 | 12-12 18:25 | 11 | unknown | unknown | unknown |
| 17 | 12-12 18:28 | 3 | unknown | unknown | unknown |
| 18 | 12-12 18:37 | 9 | unknown | unknown | unknown |
| 19 | 12-12 18:45 | 8 | unknown | unknown | unknown |
| 20 | 12-12 18:54 | 9 | unknown | unknown | unknown |
| 21 | 12-12 19:02 | 8 | unknown | unknown | unknown |
| 22 | 12-12 19:10 | 8 | unknown | unknown | unknown |
| 23 | 12-12 19:17 | 7 | unknown | unknown | unknown |
| 24 | 12-12 19:26 | 9 | unknown | unknown | unknown |
| 25 | 12-12 19:36 | 10 | unknown | unknown | unknown |
| 26 | 12-12 19:42 | 6 | unknown | unknown | unknown |
| 27 | 12-12 19:51 | 9 | unknown | unknown | unknown |
| 28 | 12-12 19:58 | 7 | unknown | unknown | unknown |
| 29 | unknown (no end checkpoint) | | unknown | unknown | unknown |
| 30 | 12-12 20:13 | 15 | unknown | unknown | unknown |
| 31 | 12-12 20:20 | 7 | unknown | unknown | unknown |
| 32 | 12-12 20:25 | 5 | unknown | unknown | unknown |
| 33 | unknown (no end checkpoint) | | unknown | unknown | unknown |
| 34 | unknown (no end checkpoint) | | unknown | unknown | unknown |
| 35 | 12-12 20:42 | 17 | unknown | unknown | unknown |
| 36 | 12-12 20:47 | 5 | unknown | unknown | unknown |
| 37 | 12-12 20:58 | 11 | 409028 | 121 | 178297 |
| 38 | 12-12 21:07 | 9 | 560883 | 158 | 219878 |
| 39 | unknown (no end checkpoint) | | unknown | unknown | unknown |
| 40 | 12-12 21:22 | 15 | 565500 | 150 | 210401 |
| 41 | 12-12 21:33 | 11 | 645870 | 160 | 214514 |
| 42 | 12-12 21:43 | 10 | 532878 | 207 | 196110 |
| 43 | 12-12 21:51 | 8 | 484380 | 157 | 177668 |
| 44 | 12-12 22:00 | 9 | 537130 | 115 | 184968 |
| 45 | 12-12 22:08 | 8 | 417672 | 157 | 182826 |

Run 2 total, first to last checkpoint: 15:19 → 22:08 UTC, 6 h 49 min. Run 1: 22:19 → 08:36, 10 h 17 min, including the pause of about 2 h.
