# Native Theft and Reclamation on Gen1Recomp: handoff

**This file records the first experiment (2026-12-07 to 12-11), and its commands expect the old
repository layout. To pick the work up, start at `HANDOFF.md` in the top folder.** The native game
of today is described in `native/README.md`; its results and the recommendation are in
`docs/adr/native-experiment-on-gen1recomp.md`.

An experiment, started 2026-12-07: PokemonTBD's Theft, Lockout and Reclamation played on
[bryanthaboi/gen1recomp](https://github.com/bryanthaboi/gen1recomp)'s FireRed runtime (a native
re-implementation in Lua on the LÖVE engine, fed from a clean FireRed ROM) instead of the ROM hack.
The question it answers: is a port of the whole mod worth it? The ROM hack in `pokeTBD/` stays the
reference for mechanics, tuning and dialogue.

## Where things are

| | |
|---|---|
| Worktree | `/Users/Admin/PokemonTBD-gen1recomp`, branch `experiment/gen1recomp` (pushed to LouiOuigie/PokemonTBD at each checkpoint) |
| Parent at the start | `380ae68` (main); rebased onto `c35ec1d` on 2026-12-08 |
| `pokeTBD/` at the start | `f410561`; `0c5b3eb` after the rebase (Max's refined sprite) |
| `gen1recomp/` at the start | `a2a5d73f` (`v0.3.95-67`), **unchanged: no engine commits were needed** |
| Campaign mod | `recomp/mod/` (`theft.lua` is the port of `pokeTBD/src/theft.c`; `main.lua` the test room, scenes and Max's battle) |
| Automated play-throughs | `recomp/drivers/` (`reclamation.lua` is the native `tools/scenarios/reclamation.txt`) |
| LÖVE 11.5 | `.tbd/love/love.app` (git-ignored; the official `love-11.5-macos.zip` from github.com/love2d/love/releases, sha256 `6795bb3a…6913`). Homebrew's cask is disabled since 2026-09-01. `/Applications/love.app` is used if present. |
| Imported FireRed data | `~/Library/Application Support/LOVE/pokemontbd-experiment/firered` (61 MB, made once from `~/PokemonTBD/Pokemon - FireRed PokemonTBD.gba`, a clean FireRed 1.0) |

## Commands (from the worktree root)

```sh
recomp/play.sh                 # play; --new starts over. Save: LOVE identity "pokemontbd-play"
recomp/run.sh reclamation      # the whole sequence in three launches, off-screen, about a minute
TBD_VARIANT=changed recomp/run.sh reclamation   # another nickname, another ace, a shiny Gen III lead
recomp/run.sh probe            # the first risk: save a nicknamed Pokemon, reload, field it as Max's
recomp/clip.py sheet .tbd/recomp/reclamation    # the screenshots in one picture
recomp/clip.py clip .tbd/recomp/reclamation/frames-refusal .tbd/clips/native-reclamation
```

`run.sh` prints `PASS`/`FAIL` lines and keeps each launch's full log, screenshots and clip frames in
`.tbd/recomp/NAME/`. Test runs start in the background and do not take the keyboard
(`SDL_MAC_BACKGROUND_APP=1`; checked with `lsappinfo front`).

## What is built, and how

- **The test room** is Viridian's Pokemon Center (it has a PC and a nurse). A new game starts there
  as LOUIE with the `sendoff` debug start's Champion team (BLAZE the ace), bag, ¥50000 and three boxed
  Pokemon. With no save the title and intro are skipped; with a save the title offers CONTINUE.
- **The Theft**: talk to Max, answer YES. `Theft.takeEverything` takes the party carried at that
  moment, the bag except key items, all but ¥3000, and seals the boxed Pokemon. Then the marked
  shortcut gives the `reclamation` debug start's Johto team and bag.
- **The Lockout** lives in the save file itself (`session.modData.pokemontbd.state`), so it is
  written and read back with the party, the PC and the bag.
- **The Reclamation**: Max (trainer 985, his ROM picture and overworld sprite) fields healed copies
  of the Stolen Party through the engine's `trainer.party` hook: ace (highest level, earlier slot on
  a tie) last. Refusals use theft.c's odds and lines; his REVIVE and "Useless! Get back here" call-back
  are ported. A loss costs nothing and he waits; a win returns everything once.

Engine seams used, most to least official:

| Need | How |
|---|---|
| Max's party | hook `trainer.party` (mod API, api 2: rows pass through whole) |
| Max the trainer, his picture, items, overworld sprite | registries `trainers`, `sprites` |
| Refusal spends the turn, with its line | registry `statuses`: a mod status whose `beforeMove` returns false |
| REVIVE decision | hook `battle.enemy_switch_or_item` |
| Scenes, NPC, YES/NO, fades, music | `src.mods.UnifiedWorld` (`queueScript`, `spawnNpc`), built by hand because an api 2 mod does not get it |
| Saved state | `mod.save` |
| REVIVE carried out on a party Pokemon | **wraps** `BattleItems.enemyUse` |
| Ace held back when Max picks his next Pokemon | **wraps** `Engine.mostSuitableMon` |
| Call-back switch in the middle of a turn | calls `Engine.performSwitch` as BATON PASS does |

The mod needs the manifest permission `engine_internals` for the last five rows.

## Gaps found in the engine (candidates for upstream issues or local engine commits)

1. **The lead enemy loses fields.** `battle_bridge.lua` copies only `LEAD_FIELDS` from party row 1
   to the lead, so its original trainer (and with it shininess) is lost. Worked around in
   `battle.started` (main.lua). The clean fix is one line in the engine.
2. **An api 3 mod cannot do this at all**: its `trainer.party` rows drop personality, IVs, EVs,
   trainer ids; its trainer records refuse `class`. Hence api 2.
3. **Drivers skip the `core.update` hook** (`main.lua`, `if driverCo`), so mod scripts never
   advance under a driver. `recomp/drivers/lib.lua` routes `game.update` through the hook.
4. **No hook for the enemy's next Pokemon, and none for obedience on the enemy side.** Both are
   wrapped functions here; they will break silently if the engine renames them.
5. **No way to hide PC boxes.** The sealed Pokemon leave the PC for the save's mod data instead.
6. A log line at every start: `pokemontbd: requires src.script.Commands…`. It comes from the
   script module's own validation running under the mod's name. Harmless.
7. `example_mew_starter` (shipped in `gen1recomp/mods/`) also loads for FireRed. It did not affect
   this scene; a full port should switch it off.

## Differences from the ROM a player would notice

- The room: a Pokemon Center instead of the ship cabin and the cave room, so the battle has the
  indoor background. No grunts walk in; the Theft is started by talking to Max.
- Text boxes page every two lines where the ROM scrolls a third line.
- During the Lockout the PC opens on "BOX 1" (empty); the ROM hides the sealed boxes and opens on
  the first open one. After the win the result is the same: sealed Pokemon first, the Stolen Party
  after them in box 1, Lockout-era Pokemon behind the sealed boxes in the same slot.
- After the win the money is ¥3000 + ¥47000 + Max's prize (¥2048). The ROM's value could not be
  compared: see the next section.
- No CHEATS menu and no L/R one-hit KO: the drivers cheat by writing HP instead.
- Not checked by ear or eye: music and sound (test runs are muted), the look of the call-back
  switch and of the shiny sparkle on Max's Pokemon (the data is checked, the animation is not).

## The reference ROM scenario does not finish

`tools/tbd.py emu run reclamation --script tools/scenarios/reclamation.txt --no-save --sheet --video`
on `roms/pokefirered-debug-reclamation.gba` (built 2026-12-06 16:53) ends with BLAZE still standing
and `FLAG_LOCKOUT_ACTIVE` set: its fixed button presses no longer reach the win (Max's FULL RESTOREs,
REVIVE and call-back were added after it was written). Its header's "money 50000" is therefore
unverified. Worth an issue on LouiOuigie/PokemonTBD.

## Next: New Bark Town and Route 29 (the native decision record)

Decided 2026-12-08: build New Bark Town on the native runtime with PokemonTBD's actual tiles,
characters, events and music, then walk onto Route 29 and back, in four sessions. The engine may be
forked freely; upstream patches come after the port.

- **Checkpoint 1 (2026-12-08): both maps are walkable with no engine change.** New Bark Town and
  Route 29 are built in the ROM hack from FireRed's own tilesets (General + Pallet Town), which the
  engine already has as the pair `pallet_outdoor`. `recomp/export_maps.py` turns the ROM hack's
  `map.json`, `map.bin`, `border.bin`, `scripts.inc` and `text.inc` into `recomp/mod/johto_maps.lua`
  (grid, border, people, signs, connections, message-only scripts); `recomp/drivers/newbark.lua`
  walks them. The second map cost nothing beyond adding its name to `MAPS` in the exporter.
  The way in is a debug door: the test room's exit leads to New Bark, Gold's house door leads back.
- **Checkpoint 2 (2026-12-08): people, events and music.** Still no engine change.
  - *Music*: `recomp/export_music.py` records each song from the ROM hack in the headless emulator
    (three minutes on its map), measures the loop from the recording and writes
    `recomp/mod/music/NAME_intro.wav` and `NAME_loop.wav` (git-ignored, about 40 MB; `play.sh` makes
    them when missing). The mod registers them with `music` and `map_songs`. Heard by nobody yet:
    the driver only checks that the engine selects the right song on each map.
  - *Longer scripts*: the exporter translates the commands it knows (`msgbox`, `faceplayer`,
    `applymovement` of the player or of the person spoken to) into rows for the mod's script
    runner (`staged` in `johto_maps.lua`); a script with any other command is reported as skipped.
  - *People with new sprites* (`actors`): put on the map by the mod (`ensureActors` in `main.lua`),
    hidden by their flag. Add the sheet to `SPRITES` in `recomp/clip.py` and to `NEW_SPRITES` in the
    exporter. *Step triggers* (`triggers`) run from the `world.stepped` event.
  - Not carried over: `textcolor` (Silver's text is not blue), so far.
- **Still to do on these two maps**: the map-name popup, wild Pokemon on Route 29, the four houses
  and the Route 46 gate (warps skipped), Cherrygrove (connection skipped).
- **Cost of the second map**: Route 29 needed one line (its name in `MAPS`) and no new code;
  its song one line in `SONGS` and one in `main.lua`.
- **Tiles become a wall later, not here.** From Route 34 on the ROM hack appends its own metatiles
  to FireRed's secondary tilesets (`tools/gen/common.py`, `append_tileset`). The engine has no mod
  tilesets for FireRed (`Schemas.lua`, `tilesets = false`). The cheapest seam found by reading the
  engine: build the pair's files (`mids.idx`, `mids_over.idx`, `mids_mid.idx`, `palettes.bin`) at
  mod load with the importer's own functions (`src/import/gba/tileset.lua`, `native_pack.lua`) from
  pret-format files, and fill `Interaction.behaviors[pair]`. Watch `collision_frlg.lua`: it has
  hard-coded metatile lists for the General tileset.
- **Map-wide scripts** (on load, on frame) are read only from the ROM's bundle
  (`src/core/game3/scripting/space.lua`); a new map needs them from its own record or from events.
- **Music** plays from audio files (`src/core/game3/mod_audio.lua`), not GBA song data: render
  the ROM hack's Johto songs, or teach the engine's m4a player to take mod songs.
- **Engine commits**: inside `gen1recomp/`, `git switch --create pokemontbd`, commit, push to our
  fork (to be created under LouiOuigie on the first engine change, and set as the submodule's URL),
  then commit and push the parent's new pin. Today there are none.
- **Checkpoints**: after each playable stage push `experiment/gen1recomp` and give the launch
  command and one thing to try.
- Give `reclamation.lua` a fixed random seed (`require("src.core.game3.rng").SeedRng`) once a test
  needs the same battle twice; today it reacts to whatever Max's AI does.
- A scene's text must never be shown while the screen is faded out: the engine draws the fade over
  the text box. `reclamation.lua` takes screenshots in the middle of the Theft for this reason.

## What the ROM hack has gained since this branch began (for a full port)

Read `docs/johto-status.md` and `docs/adr/0011-kanto-stays-closed-until-the-reclamation.md` on
main before porting any of this; as of 2026-12-11 the ROM plays through the Johto League, the
Reclamation and the return to Kanto. What differs from what this branch built:

- **The Reclamation has a place and an ending now.** It happens in the Rocket hideout under
  Mahogany's shop (TeamRocketBase_B3F), reached with LANCE after the first Johto Hall of Fame
  (VAR_RECLAMATION_SCENE 1 to 3). After the win MAX refuses to hand the team over until GIOVANNI
  walks in and orders it. The test room here (a Pokemon Center, MAX giving everything back at
  once) is the older design; `theft.lua`'s rules are unchanged.
- **Winning it opens Kanto**: FLAG_HIDE_KANTO_BLOCKERS, VAR_KANTO_OPEN (ADR 0011). Nothing of
  that exists natively.
- **The Lockout no longer means "kept out of Kanto"**, only that nothing owned before the Theft
  is available (GLOSSARY on main).
- The sealed boxes are hidden boxes in the ROM (boxes below `stolen.sealedBoxCount` while
  FLAG_LOCKOUT_ACTIVE); here the sealed Pokemon leave the PC (kept, by the project owner's word,
  2026-12-08).
- The Johto League (WILL, DORI, ANDREW, KAREN, SILVER; ids 1068 to 1074), Victory Road, Routes
  26, 27, 45, 46, the Magnet Train and the way home are built in the ROM and untouched here.
  DORI and ANDREW exist natively only as two trainers for the portrait comparison.
- New Bark Town now connects east to Route 27 (the exporter lists it as skipped).

## Checkpoints 3 and 4 (2026-12-11)

- **Day and night** (`recomp/mod/daynight.lua`, issue #56): one clock for the light outdoors and
  the grass. The exporter splits the ROM's single Route 29 table by Crystal's three times of day
  (`encounters` in `johto_maps.lua`). `recomp/drivers/daynight.lua` sets the hour and meets a
  SENTRET at noon and a HOOTHOOT at 22:00. The light is one multiply-blended rectangle drawn after
  the world (`FieldView.draw` wrapped): it does not touch text boxes, and does not tint battles.
- **Map names** on arrival come from the exporter (`landmarks`, engine section indexes from 230).
- **Portraits** (`recomp/mod/portraits.lua`, `recomp/export_art.py`): the engine composes the
  battle at 240x160 and shrinks any mod portrait to 64x64 (`Gen3Compat.centredEntry`), so the full
  pictures are drawn over the finished frame from the `render.hud` hook, at window resolution.
  Anything drawn that way is on top of the whole battle picture; it works because the portrait
  stands where nothing overlaps it.
- **The wide view**: `require("src.render.Zoom").offset = -2` (keys `-` and `=` in play).
- **Exporter spot check on later maps** (not built): Route 34 uses stock tiles and first breaks on
  `MSGBOX_AUTOCLOSE`, then on its trainers (`trainerbattle` scripts). Route 35 is the first map
  with a custom metatile (0x2D9, appended to the Pallet Town tileset); it too breaks on trainers
  before tiles. So the next wall for the exporter is trainer scripts, then appended metatiles.
- Questions waiting for the project owner: `recomp/QUESTIONS.md`.

## Checkpoints 5 and 6 (2026-12-11): the film, the survey, and two ways to bring the game across

**Recording.** `recomp/drivers/rec.lua` records what every sound source does during a clip;
`recomp/mix.py` rebuilds the soundtrack; `recomp/tour.sh` plays the tour and writes
`.tbd/clips/native-tour.mp4` (one encode: `recomp/clip.py film`). Inspect a recording, not only
the PASS lines: the Theft's black screen, the missing POKeMON row in START and the film's sound
stored as an edit list were all invisible to the checks that read game state.

**Music.** `recomp/sdat.py` renders HeartGold's songs from the sound archive in the pokeheartgold
reference; START > BGM switches between that and PokemonTBD's arrangement. Nobody has heard
either through the native engine yet.

**Survey** (`recomp/survey.py`): of the 200 maps the ROM hack added, 144 use stock FireRed tiles,
51 appended metatiles, 5 a tileset the hack made; of 1713 scripts, 650 export today and 1063 need
trainer battles, flags and jumps.

**Route A, the mod with exporters (what checkpoints 1 to 5 built).**
- Tiles are solved without an engine change: `recomp/mod/tilesets.lua` + `recomp/export_tiles.py`
  (spot check: `recomp/drivers/tiles.lua`, needs the second mod `recomp/mod_tiles_demo` linked by
  hand, see the driver's header). Not adopted by `main.lua`; the lines to adopt it are in the
  commit "Spot check: the ROM hack's own tiles".
- Scripts: the engine's own script machine runs ROM-hack scripts with flags and jumps by name
  (`recomp/drivers/scriptprobe.lua`), so the remaining 1063 need an assembler from `scripts.inc`
  to the engine's rows, plus trainers registered from `src/data/trainers.h`. Not built.

**Route B, importing the ROM hack's own ROM (checkpoint 6, the recommended one).**
- The engine fork (`gen1recomp/`, branch `pokemontbd` on LouiOuigie/gen1recomp, commits
  `319e2f2f` and `53fb9e0c`, 384 lines) makes the FireRed importer symbol-driven when
  `TBD_ROM_SYMBOLS` is set: every hard-coded address is translated from pret's FireRed symbol
  table (`.tbd/vanilla.sym`, from the `symbols` branch of pret/pokefirered) to the ROM hack's
  `.sym`, and counts are derived from the ROM. Without the variable the engine is upstream's.
- `recomp/hackimport.sh import` imports `roms/pokefirered-debug-playtest.gba` in about 22 s into
  the LOVE identity `pokemontbd-hackimport`: 625 maps, 1082 trainers, 372 songs.
  `recomp/hackimport.sh` runs `recomp/drivers/hackimport.lua` on it (no mod): New Bark Town, a
  sign, a person, the door of Gold's house, Route 29, a trainer battle on Route 35, hack-made
  tiles and sprites. `recomp/hackimport.sh hackimport_sweep` loads all 200 added maps.
  `recomp/hackimport.sh hackclip` records the clip in the film; the engine's synthesiser plays
  the hack's songs with the same notes as the ROM (pitch profile 0.999 and 0.993).
- What does not come across is the ROM hack's C code: 27 script specials FireRed lacks (Theft,
  Bug Contest, Underground switches, Headbutt, Whirlpool...), the new-game start and scenario
  picker, battle changes (the Reclamation's refusals, REVIVE), the save additions. The engine
  logs and skips an unknown special. `recomp/mod/theft.lua` and the battle part of
  `recomp/mod/main.lua` already are that port for the Theft and the Reclamation; they were written
  against vanilla data and have not been run on the imported hack.
- Next steps on this route: bake the map groups and special ids into the cache so playing needs
  no variables; start a new game at the hack's start; load the mod on the imported data and move
  the Theft and Reclamation onto the hack's real maps; real map-section names; then walk the game.
- Risk: upstream changes to `versions_frlg.lua` and the SHA-1 checks will conflict with the fork.
