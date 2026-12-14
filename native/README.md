# PokemonTBD on the native engine

The native game is the ROM hack itself: `tools/native.py` builds `pokeTBD/`, has the engine fork
(`gen1recomp/`, branch `pokemontbd` of LouiOuigie/gen1recomp) import that ROM through its symbol
file, and loads the mod in `native/mod/`, which supplies what the ROM hack does in C. `recomp/`
is the earlier experiment (a mod fed by per-map exporters on vanilla FireRed data), kept as a
record; its capture code (`recomp/clip.py`, `recomp/mix.py`, `recomp/drivers/rec.lua`) is still used.

    tools/native.py play            build, import if the ROM changed, launch
    tools/native.py run DRIVER      play native/drivers/DRIVER.lua off-screen; PASS/FAIL lines,
                                    log and screenshots in .tbd/native/DRIVER/
    tools/native.py scenes [NAME]   the scene checklist (native/scenes.py), or replay scenes
    tools/native.py sheet DIR       a driver's numbered screenshots in one picture

## How the mod is laid out

- `native/mod/core.lua`: `ctx`, shared by every part: `ctx.game()`, `ctx.session()`, `ctx.state()`
  (the mod's table inside the save), `ctx.C` (the ROM hack's constants by name, generated into
  `native/mod/constants.lua` from `pokeTBD/include/constants/*.h` and `data/specials.inc`),
  `ctx.flag/setFlag/var/setVar` by the ROM hack's names, `ctx.special(name, fn)` for a script
  special the ROM hack wrote in C, `ctx.onFrame(fn)`.
- `native/mod/parts/NAME.lua`: one area of the game's own code each, `return function(mod, ctx) end`.
  Every file in `parts/` loads by itself, in name order. One writer per file.
- The mod has the manifest permission `engine_internals`: it may `require("src....")` engine
  modules and wrap their functions. Prefer the mod API and data; wrap an engine function when
  there is no seam; change the engine (below) when a wrap would be fragile or the engine is wrong.

## Drivers (the native scenarios)

`native/drivers/NAME.lua` returns `function(game)`; `native/drivers/lib.lua` has the helpers
(`L.boot`, `L.walk`, `L.face`, `L.tap`, `L.through`, `L.toCommand`, `L.useMove`, `L.lines`,
`L.said`, `L.check`, `L.note`, `L.shot`, `L.clip`, `L.finish`). A driver with several launches on
one save has a header line `-- phases: a b c` and reads `os.getenv("TBD_PHASE")`.
`recomp/drivers/*.lua` are worked examples (they target the old vanilla-data mod).

Rules learned the hard way:
- A driver that reads game state can pass while the screen is wrong (text under a fade, a
  missing menu row, a film with broken sound). Every scene driver takes screenshots in the
  middle of the scene, and whoever writes it LOOKS at them (`tools/native.py sheet`).
- Under a driver the engine skips the `core.update` hook; `lib.lua` routes the step through it.
- The battle is random. A driver reacts to what is on screen instead of counting presses.

## Rules for whoever works here (people and agents)

- Never launch the game so that it takes the screen or keyboard: only `tools/native.py run`.
  `tools/native.py play` is for the project owner.
- Touch nothing outside this worktree. ROMs, imports, saves and captures stay in `pokeTBD/`,
  LOVE identities named `pokemontbd-native*`, and `.tbd/native/`.
- The ROM hack (`pokeTBD/`) is the source of truth for dialogue, teams, tuning and progression:
  port, do not redesign. Do not edit `pokeTBD/`.
- Engine changes: in `gen1recomp/` on branch `pokemontbd`, small commits with a message that says
  why, ending `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`. Anything specific to an
  imported ROM hack must be inert unless `TBD_ROM_SYMBOLS` is set. Push to the remote `tbd`
  (`git -C gen1recomp push tbd pokemontbd`) before the parent commit that pins it.
- Parent commits: stage named paths only (several workers share this worktree).
- `docs/surprise-spoilers.md` holds things the project owner asked not to be told without a
  warning. Do not put its content in reports, commit messages or file names.
