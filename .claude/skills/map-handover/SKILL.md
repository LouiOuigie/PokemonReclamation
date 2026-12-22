---
name: map-handover
description: Checks to run before handing the user a ROM or reply after changing a map, tileset, sprite or NPC placement in Pokémon Reclamation, and what to do when the user reports a visual bug. Use whenever a map, tile, sprite or object position changed, or the user sends a screenshot of something that looks wrong.
---

# Map handover

Why this exists: in the first week the user reported about 45 map and graphics bugs. Cut-off trees
came back 9 times and missing shorelines 6 times, because each fix repaired one spot and added no
check. The two bug classes that got a lint rule never came back. So the rule of this skill is:
**every visual bug ends as a check, and every handover passes the checks.**

All of this is fast (lint takes under a second). None of it needs a full rebuild.

## Before handing over

1. **`tools/reclamation.py lint` must print `0 problem(s)`.** It covers doors, exits, people on furniture,
   triggers that can be walked around, and cut trees at map edges. If a problem is on purpose, add
   it to `LINT_INTENDED` in `tools/reclamation.py` with the reason, after checking the map (render it; do
   not guess). Never add an entry to make a real bug quiet.
2. **A generator that stops with "the map plan needs fixing" is right.** Fix the plan (see
   `shore_lips`, `no_cut_trees` in `tools/gen/common.py`); do not weaken the check.
3. **Look at the seams in the emulator, not in a render.** Renders do not show the border filler or
   the neighbouring map. Take one screenshot at each of: every map edge the player can stand near,
   every connection to a neighbour, the outline of every stamped building, the south edge of every
   body of water. Put them on one sheet (`emu run ... --sheet`) and look at it.
4. **Name every placeholder in the reply.** Stand-in sprites, simplified maps, copied rooms: say so,
   so the user does not discover them.
5. **Build one checkpoint, the one the patch is played from** (`tools/reclamation.py rebuild-all NAME
   --no-release`), and confirm the change is in that ROM with a screenshot of the changed spot.
   Twice a fix never reached the ROM.

## When the user reports a visual bug

1. Fix the spot.
2. Search every map for the same class of bug (`tools/reclamation.py lint`, or a quick script over the
   layouts), and fix those too.
3. **Add a check in the same turn**: a lint rule in `tools/reclamation.py`, or a hard stop in the
   generator. If a check is not possible, say why in the reply.
4. Screenshot the reported spot in the rebuilt ROM and send it with the ROM.

## Friction

If a Friction item was already in an earlier report, do not report it again: fix it now if it is
small, otherwise open a GitHub issue (see `docs/agents/issue-tracker.md`).
