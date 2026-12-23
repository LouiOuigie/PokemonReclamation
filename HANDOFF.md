# Pokémon Reclamation on Gen1Recomp: start here

**Shelved on 2026-12-22 until after version 1.0.** This page is for whoever picks the experiment up
again, person or Claude session, with nothing but this repository. It says what exists, how to run
it, what is known not to work, and what to do first.

The question was whether the game should move from a FireRed ROM hack to
[Gen1Recomp](https://github.com/bryanthaboi/gen1recomp), a rewrite of the FireRed engine in Lua that
runs as an ordinary program. **Decision: FireRed ships as 1.0.** The case for switching afterwards is
[issue #116](https://github.com/LouiOuigie/PokemonTBD/issues/116), by Max Coplan, who ran this build.

## The idea in one picture

```
game/  (the ROM hack, as on main)
   |  tools/native.py build
   v
pokefirered.gba + .sym (the list of where everything is in the ROM)
   |  tools/native.py import       gen1recomp/ reads maps, text, scripts, trainers, music, art
   v
imported game data   +   native/mod/ (Lua: what the hack does in C, and the native-only ideas)
   |  tools/native.py play
   v
the native game
```

A new map, line or trainer in `game/` arrives by itself with the next import. A change to the hack's
**C code** does not: it has to be written again in Lua in `native/mod/`.

## Where everything is

| What | Where |
|---|---|
| The work | branch `experiment/gen1recomp` of LouiOuigie/PokemonTBD (not merged; `main` has no trace of it) |
| The engine fork | submodule `gen1recomp/`: branch `pokemontbd` of [LouiOuigie/gen1recomp](https://github.com/LouiOuigie/gen1recomp), at `7fa1f882`, 30 commits of ours on top of upstream |
| The game version it plays | `game/` as on main at `b429df5f4` (2026-12-22) |
| The mod | `native/mod/`; how it is laid out: [native/README.md](native/README.md) |
| Automatic play-throughs ("drivers") | `native/drivers/` |
| The scene checklist | `native/scenes.py`, printed by `tools/native.py scenes` |
| Measurements and the decision | [docs/adr/native-experiment-on-gen1recomp.md](docs/adr/native-experiment-on-gen1recomp.md) |
| Open questions, and the owner's design decisions | [recomp/QUESTIONS.md](recomp/QUESTIONS.md) |
| The first experiment (2026-12-07 to 12-11) | `recomp/`, a record: [recomp/HANDOFF.md](recomp/HANDOFF.md). Its scripts expect the old repository layout and are not maintained. `clip.py`, `mix.py`, `sdat.py` and `mp4.swift` in it are still used. |

Only on the owner's Mac, in `/Users/Admin/PokemonTBD-gen1recomp` (a Git worktree of this branch) and
out of Git: the finished films in `.tbd/clips/`, the last test run's pictures in `.tbd/native/`.
Everything there can be made again with the commands below.

## Set it up on a Mac

`tools/native.py` is macOS only: it starts LÖVE with `open` and reads `~/Library`. Max's report in
issue #116 is from "my PC"; how it was started there is not recorded here, so ask Max first if you
need Windows or Linux.

You need [uv](https://docs.astral.sh/uv/), Apple's command line tools (`xcode-select --install`), and
the FireRed build tools. The owner's Mac has them from Homebrew:
`brew install arm-none-eabi-binutils arm-none-eabi-gcc libpng pkgconf` ([game/INSTALL.md](game/INSTALL.md) has other ways). No FireRed ROM is needed: the game is
built from source.

```sh
git clone --branch experiment/gen1recomp --recurse-submodules --shallow-submodules \
  https://github.com/LouiOuigie/PokemonTBD.git reclamation-native
cd reclamation-native
git clone --depth 1 https://github.com/pret/agbcc
(cd agbcc && ./build.sh && ./install.sh ../game)
```

Then LÖVE 11.5, the program that runs the engine. `/Applications/love.app` is used if it is there;
otherwise put it inside the checkout:

```sh
mkdir -p .tbd/love
curl --location --output .tbd/love/love-11.5-macos.zip \
  https://github.com/love2d/love/releases/download/11.5/love-11.5-macos.zip
shasum -a 256 .tbd/love/love-11.5-macos.zip
unzip -q .tbd/love/love-11.5-macos.zip -d .tbd/love
```

The checksum must be `6795bb3a1656af6a2fdfe741e150787b481886d3a280327a261a3fdded586913`.

Check the setup:

```sh
tools/native.py run smoke
```

The first run builds the ROM, imports it and makes the HeartGold music (about two minutes on the owner's Mac). It is done
when the last line says `== smoke only: ok`.

All checkouts on one Mac share one imported game (`~/Library/Application Support/LOVE/pokemontbd-native`).
Two checkouts with different ROMs import again each time you change between them. That is safe, only slower.

## Play it

```sh
tools/native.py play                          # continue, or a new game
tools/native.py play --new --scenario summons # start at Oak's Summons
```

`--new` erases the save of `play`. Leave it out to keep it. `--scenario` takes any of the names in
`tools/reclamation.py`'s debug starts (`sendoff`, `violetcity`, `league`, `reclamation`, `masters`...).

| Key | Does |
|---|---|
| Arrows, `Z`, `X`, `Esc`, `Tab` | Move, A, B, START, SELECT (`Return` is A, not START) |
| `-` and `=` | Pull the camera back, bring it in |
| `3` | Tilt the view: off, 15, 35, 50 degrees |
| START > BGM | HeartGold's music or the ROM hack's own |
| START > SCENARIOS | Jump to another story point |

**`play` takes the screen and keyboard: it is for a person.** An automated session uses only
`tools/native.py run`, which stays off-screen. The owner asked for this twice.

## Reproduce the experiments

`tools/native.py sheet .tbd/native/NAME` puts a run's screenshots in one picture. **Look at it:** a
driver reads the game's state and can pass while the screen is wrong.

### What issue #116 shows

| In the issue | See it by hand | Automatic check |
|---|---|---|
| A stolen Pokémon refuses Max and remembers a win | `play --new --scenario reclamation`, go up to Max and fight. A refusal is by chance, so it may take some turns | `run experience_history homecoming` (refusals forced) |
| The team comes home, one by one | Win that battle | the same run |
| The game remembers who landed the last hit on Falkner, also after quitting | `play --new --scenario violetcity`, beat Falkner. The record is only shown at the Reclamation | `run experience_history record kept` |
| The camera pulls back while the sun goes down | `-` during play; the light follows the Mac's clock | `run experience_camera` (still pictures), `run film_reel town --speed 1` (noon to night, no pull-back). No driver does both at once |
| The Route 27 fisherman: "Then welcome home, I guess!" | `play --new --scenario route27`, SURF east | `run scene_route27` |
| All 200 added maps are imported | | Loaded one by one on 2026-12-11 by `recomp/drivers/hackimport_sweep.lua`, which no longer runs as it is. Not repeated since, but the drivers visit many of them |

In the scenario starts the team's memories are a **sample** (`SAMPLE` in
`native/mod/parts/history.lua`), because that team is made in one stroke. A team that is really
played gets real ones.

### Everything else

```sh
tools/native.py scenes                 # the 30 story scenes, what each covers and leaves out
tools/native.py scenes theft           # replay one
tools/native.py suite                  # every driver, six at a time, about 7 minutes
native/measure.sh                      # how long an edit takes, ROM against native, about 5 minutes
```

A film with sound. `run ... --speed 1` records at real speed (about 10 minutes for these three, one after
the other), `film` joins the recordings:

```sh
tools/native.py run film_reel --speed 1
tools/native.py run scene_theft --speed 1 --variant film
tools/native.py run experience_history homecoming --speed 1
tools/native.py film .tbd/clips/reel.mp4 \
  'card:Real time of day|(the clock is sped up here)' .tbd/native/film_reel/frames-town \
  'card:The Theft' .tbd/native/scene_theft-film/frames-theft@240-1180 \
  'card:New: your team remembers|(sample histories)' .tbd/native/experience_history/frames-history
```

`FOLDER@240-1180` takes only those pictures (30 a second). One whole battle with Max at normal speed
is `TBD_TIMEOUT=2400 tools/native.py run scene_reclamation normal --speed 1`: about 24 minutes. Battles are random, so
choose the cuts again after each recording.

## What works

Full run on 2026-12-22, on a quiet Mac: **40 of 40 drivers pass** in 397 s. Repeated the same evening
in a new clone of this branch while other sessions kept the Mac busy: 38 of 40 in 969 s, and the two
that failed (`basics`, `scene_slowpoke_well`) passed when run again alone. **Battles are random**: in
both, a wild or stolen Pokémon knocked out the player's lead in one hit, and the driver does not know
how to go on from there. So run a failed driver once more alone before looking for a bug.

- **The story.** All 30 scenes on the checklist can be played, from Oak's Summons through the Theft,
  Johto, the Reclamation and the way home to the Masters League and Oak's last battle. 28 pass, 2 are partial.
- **Saving, quitting and continuing**, with the stolen team, the sealed PC and the team's memories in the save.
- **The team's history** (native only). Each Pokémon records the opponents it knocked out and the
  Leaders, Elite Four, Champions and Bosses it helped to beat. The record travels with it through the
  Theft and the save. One extra line at its first refusal, and the homecoming after the win.
- **Day and night**: gradual light, Crystal's species by time of day. **Full-size battle portraits.**
  **HeartGold's music** as a choice. **The wide camera.**
- **Changing a battle rule without a build**: the mod is read at launch.

## What does not work, or is not known

**Never tried**
- **On an iPhone.** See "What to do next".
- **Played from start to finish.** Scenes were tested one at a time, many from a scenario start, with
  most battles shortened by the driver. Each scene's `notes` in `native/scenes.py` say what was skipped.
- **Listened to by the people who worked on it here.** The sound was measured, not judged by ear.

**Known to be wrong or different from the ROM hack**
- `silver-cherrygrove` is partial: losing to Silver leaves the player stuck in Elm's lab. Main fixed this after our copy
  of `game/` (`e9fe15a8b`), in map scripts, so taking in main should bring the fix. Then change the
  loss part of `native/drivers/scene_silver_cherrygrove.lua`, which describes the bug.
- `kanto-blockers` is partial: Route 27 and Tohjo Falls are not walked from end to end.
- The PC does not show the sealed boxes as hidden; the sealed Pokémon are kept outside it and return later.
- The Magnet Train's fade has a fixed length; the Mystic Ticket is not given at the Hall of Fame; the
  Unown puzzles and the Bug Contest use ordinary menus; signs use the dialogue frame.
- Three things copied faithfully from the ROM hack that look like its own bugs: the Masters Elite Four
  and Champion Gold open with Blue's portrait, Max wears the grunt's sprite in the Theft cabin, and
  the S.S. Anne can be boarded after the Send-off (this one was not checked in the ROM).

**Costs of having two versions**
- Native did not make everyday edits faster: a line of dialogue took 57 s to see, against 23 s in the ROM.
- Every change to the hack's C has to be made twice.
- The engine changes quickly: 73 upstream commits came in during the last stretch. They merged cleanly.
- There is no way yet for a player to install it. The engine's licence (`gen1recomp/LICENSE.MD`) wants
  its credit line and does not allow its launcher to be reused.

## What to do next

Recommended order when 1.0 is out. The first two steps decide whether the rest is worth doing.

1. **Take in main.** `git merge origin/main`, then `tools/native.py suite`. Text, maps and scripts
   arrive by themselves. For C, list what changed since our copy and port only that:
   `git log --oneline b429df5f4..origin/main -- game/src game/include`. On 2026-12-22, ten commits
   later, there was nothing to port: only six script and text files in `game/` had changed.
2. **Get it onto the owner's iPhone.** This is the real test, because the owner plays there. The
   engine has an iPhone app (`gen1recomp/docs/ios-install.md`; needs Xcode, about 15 GB, and
   signing again every 7 days with a free Apple ID). **Building it unchanged will not be enough**; from reading the code:
   - Our importer is switched on by environment variables (`TBD_ROM_SYMBOLS`, `TBD_ROM_VANILLA_SYMBOLS`,
     `TBD_ROM_FILE`), which a phone app does not have. They are needed **during play too**, not only for the import:
     `src/core/game3/field.lua`, `scripting/natives.lua` and `scripting/space.lua` in the engine, and
     `masters.lua` and `rematches.lua` in the mod, look things up in the ROM or its symbols.
   - `native/mod/parts/scene_kanto.lua` reads the Magnet Train's pictures straight from `game/` on disk.
   - So first make the import write everything the game needs into its data folder, and make `play` work with none of
     these variables. That can be done and tested on the Mac, before any Xcode. Then package that
     folder and the mod with the app.
3. **One person plays from a new game to the Reclamation**, with their own team. This is what issue
   #116 proposes, and the only way to know whether the memories land when they are real.
4. **Then choose one version** and stop keeping two.
5. **If it is this one, grow the team's history first.** It is the best reason to switch. The GBA save has
   about 360 bytes left (ADR 0003): perhaps enough for a few bytes on each of six Pokémon, not for
   a record on every one. Ideas, not built: the same history for the Johto team; more than one kind of
   memory in a refusal; showing the record in the summary screen. The owner has not yet approved the lines
   as they are (`recomp/QUESTIONS.md`).

Leave for later: free camera rotation (the engine cannot do it for FireRed), offering our engine
changes upstream, an installer for players.

## Rules that still hold

From the owner, during the experiment:

- The ROM hack is the source of truth for dialogue, teams, tuning and story. Port, do not redesign, and do not edit `game/` here.
- ROMs, imported data, rendered music and saves stay out of Git. The engine fork is public.
- Push the engine fork before the commit here that points to it.
- `docs/surprise-spoilers.md` holds surprises the owner does not want to be told about without a warning. Call the Celadon scene "the side scene".
- Work on this branch; nothing about it goes to main unless the owner asks.
