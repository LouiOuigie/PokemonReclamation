# PokemonTBD on the native engine

**New here? Read [HANDOFF.md](../HANDOFF.md) first**: what this is, setting up, playing, what works and what
comes next. This page is for changing the mod.

The native game is the ROM hack itself: `tools/native.py` builds `game/`, has the engine fork
(`gen1recomp/`, branch `pokemontbd` of LouiOuigie/gen1recomp) import that ROM through its symbol
file, and loads the mod in `native/mod/`, which supplies what the ROM hack does in C. `recomp/`
is the earlier experiment (a mod fed by per-map exporters on vanilla FireRed data), kept as a
record; its capture code (`recomp/clip.py`, `recomp/mix.py`, `recomp/drivers/rec.lua`) is still used.

    tools/native.py play            build, import if the ROM changed, launch
    tools/native.py run DRIVER      play native/drivers/DRIVER.lua off-screen; PASS/FAIL lines,
                                    log and screenshots in .tbd/native/DRIVER/
    tools/native.py suite           every driver, six at a time, one line each (about 7 minutes)
    tools/native.py scenes [NAME]   the scene checklist (native/scenes.py), or replay scenes
    tools/native.py sheet DIR       a driver's numbered screenshots in one picture
    tools/native.py film OUT ITEM.. clips with sound; an item is a frames folder, a part of one
                                    (`FOLDER@120-600`, 30 pictures a second) or `card:TEXT`

## How the mod is laid out

- `native/mod/core.lua`: `ctx`, shared by every part: `ctx.game()`, `ctx.session()`, `ctx.state()`
  (the mod's table inside the save), `ctx.C` (the ROM hack's constants by name, generated into
  `native/mod/constants.lua` from `game/include/constants/*.h` and `data/specials.inc`),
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
- Touch nothing outside this worktree. ROMs, imports, saves and captures stay in `game/`,
  LOVE identities named `pokemontbd-native*`, and `.tbd/native/`.
- The ROM hack (`game/`) is the source of truth for dialogue, teams, tuning and progression:
  port, do not redesign. Do not edit `game/`.
- Engine changes: in `gen1recomp/` on branch `pokemontbd`, small commits with a message that says
  why, ending with the attribution line the session gives. Anything specific to an
  imported ROM hack must be inert unless `TBD_ROM_SYMBOLS` is set. Push to the remote `tbd`
  (`git -C gen1recomp push tbd pokemontbd`) before the parent commit that pins it.
- Parent commits: stage named paths only (several workers share this worktree).
- `docs/surprise-spoilers.md` holds things the project owner asked not to be told without a
  warning. Do not put its content in reports, commit messages or file names.

## The game moved on 2026-12-22

The ROM hack's source is `game/` (it was the submodule `pokeTBD/`); its tool is
`tools/reclamation.py` (was `tools/tbd.py`). The game is called Pokemon Reclamation. Scripts, text
and C changed since the first drivers were written (about 380 files): read the scene in `game/` as
it is now, and expect lines, flags or trainers to differ from what an older driver checks.

## What exists

- `parts/theft.lua` + `theft_rules.lua`: the Theft's three script functions, Max's battle with the
  Stolen Party; exports `Theft`, `forceRefusal`, `lastRefusal`, `theftTake`, `theftReturn`.
- `parts/scenarios.lua`: the ROM hack's debug starts (34 on 2026-12-22). In a driver:
  `local tbd = game.mods.exports.pokemontbd; tbd.freshGame(); tbd.scenario("reclamation")`
  (see `native/drivers/scenarios.lua`). Several new games in one process: always `tbd.freshGame()`.
- `parts/trainer_flags.lua`, `parts/new_game_flags.lua`: engine rules corrected for the hack.
- `parts/history.lua`: the team's history, a native-only experiment. `mon.life` travels with each
  Pokemon (foes beaten, which Leaders and Champions, days away); a stolen Pokemon remembers once
  when it refuses Max, and comes home at the Reclamation. The test team has a sample life;
  `exports.history.enabled = false` gives the ROM's scene.
- `parts/masters.lua`, `masters_teams.lua`, `whirlpool.lua`, `scene_*.lua`: the scenes' own C code.
- `parts/daynight.lua`, `portraits.lua`, `music.lua`, `camera.lua`: the experience features.
  A driver that needs daylight sets the test clock (see `native/drivers/experience_daynight.lua`).
- `tools/native.py sheet DIR` wants screenshots named `NN-name.png`.

## Porting and testing a story scene

A scene on the imported game is the ROM's own script, text, movements and trainers, run by the
engine's script interpreter. What can be missing or wrong: a script function the hack wrote in C
(`special NAME`: register it with `ctx.special` in your part), C-side rules (battle rules, free
losses, the Hall of Fame, FLY), an engine gap or bug in a script command, movement, fade, object
show/hide, camera, sound, or something the importer reads wrongly. The job is to make the scene
play as it does in the ROM hack, and to prove it:

1. Read the scene in `game/` (`data/maps/MAP/scripts.inc`, `text.inc`, `map.json`, the C it
   calls) and write down what the player sees, in order: every line, movement, choice, battle,
   and what is different afterwards (flags, vars, items, party, where the player is).
2. Write the driver `native/drivers/scene_NAME.lua`: start from the scenario named for it, walk
   to the trigger with real steps, press A through the scene, and check both the words
   (`L.lines`/`L.said` against the source text, in order) and the consequences. Take a
   screenshot at every beat (each speaker, each movement's end, each choice, the battle's
   start, the screen after), then LOOK at them: who stands where, facing where, is the text
   visible, is anybody missing or doubled, is the screen black when it should not be.
   A driver reads text the player may not be able to see, so the pictures are the test.
3. Exercise each choice both ways and each persistent consequence: leave the map and come
   back, save, quit and continue (a second phase) where the scene changes the world for good.
   Where a battle can be lost without a white-out, lose it once.
4. Where the campaign connects two scenes, go through the real entrance (the door, the warp,
   the script's own warp) instead of teleporting.
5. Fix what is wrong: in your own part `native/mod/parts/NAME.lua` first; in the engine when the
   engine is wrong (then every scene gains). Say in the report which it was.
6. In the driver's header comment: `-- scene: NAME`, how it starts (`scenario X` or
   `progression from Y`), and what it does not cover.

Battles in scene drivers may be shortened (`L.foeToOneHp`, a strong party from the scenario)
unless the scene's point is the battle. Never shorten the thing being tested.
