# Questions for the project owner

## Open on 2026-12-22

1. Accept the recommendation in `docs/adr/native-experiment-on-gen1recomp.md` (ship the ROM, keep
   this branch for later)?
2. The team's history (`native/mod/parts/history.lua`): keep it, and are its lines right?
3. Night battles use a night background (`DayNight.battleLight`). Keep?
4. ROM hack bugs found here, not changed on main: losing to Silver at Cherrygrove leaves the player
   stuck in Elm's lab; the Masters Elite Four and Champion Gold open with Blue's portrait; Max wears
   the grunt sprite in the Theft cabin; the S.S. Anne can be boarded after the Send-off.

## Working decisions given on 2026-12-13 (questions 1 to 13 below are answered by these)

- **Day and night**: Crystal's time bands and encounter splits as a starting point where the routes
  correspond; PokemonTBD's authored encounters, rates and difficulty are preserved. The system
  clock with a test override; gradual lighting with the warm evening. FireRed's battle lighting and
  map-name frame stay for now; night battle lighting may be tried where it improves a scene and
  keeps it readable.
- **Portraits**: the original full-resolution portraits for Max, Dori and Andrew; the original
  80x80 HeartGold portraits wherever PokemonTBD uses that set.
- **Music**: from the pinned HeartGold/SoulSilver reference; PokemonTBD's original tracks stay
  where it has them.
- **Camera**: the wider view stays; free rotation gets a bounded trial if a specific scene would
  benefit enough to show the difference.
- **Where things live**: the native decision, glossary and work stay on the experiment branch,
  with no pointer from main for now. Engine code in the existing public fork, with ROMs, extracted
  assets and saves kept out of it. NumPy and other packages are fine as development-tool
  dependencies where they earn their place.
- **Route**: direct ROM import is the native game's foundation; the map exporter is a record.

## The earlier questions, as asked on 2026-12-11


Collected while building the New Bark Town and Route 29 experiment, with what was built in the
meantime. Each is answered "as built" until you say otherwise.

1. **Which Pokemon at which time of day (issue #56).** As built: Crystal's three times (morning
   from 4, day from 10, night from 18) decide the species; the ROM hack's table keeps its slots,
   levels and encounter rate; a slot whose species Crystal does not have at that time takes the
   species at the same place in Crystal's list. On Route 29 that gives PIDGEY, SENTRET, RATTATA,
   HOPPIP by day and HOOTHOOT, RATTATA at night. Is that the rule you want for every route, or do
   you want to write the day and night tables by hand?
2. **The clock.** As built: the computer's clock. Crystal and HeartGold ask the player for the time
   and keep their own. Real time, or a clock the game keeps (so that night can be reached by
   playing)?
3. **The light.** As built: it changes gradually and has an orange evening (HeartGold's idea);
   Crystal steps between three palettes. Battles are not tinted (a night battle shows the day
   background). Keep the gradual light? Tint battles at night too?
4. **Full pictures of Max, Dori and Andrew in battle.** As built: on by default. Max's picture is
   pixel art and sits well beside the Pokemon; Dori's and Andrew's are smooth illustrations, much
   more readable than their 64x64 versions but in a different style from everything around them.
   Keep all three, only Max's, or none?
5. **HeartGold portraits at their own size.** The ROM shrinks the larger HeartGold portraits to fit
   FireRed's 64x64 frame (ADR 0010). Natively they can be shown at 80x80, pixel for pixel (tried
   on Chuck: crisper, and larger than FireRed's own trainers). Do that for all thirteen?
6. **Music: PokemonTBD's arrangement or HeartGold's.** Both are in the game (START > BGM) and in
   the film (part 8). I cannot hear them, so this one is yours. What I can measure: same key and
   notes; HeartGold's has a 7.5 s opening before its loop and a 52.5 s loop against 37.8 s; its
   render comes from my own synthesiser for the DS format, whose balance and note tails are
   approximations. Which fits the game?
7. **The camera.** Pulling back works today (keys `-` and `=`). Free rotation does not exist for
   FireRed in the engine or in any mod found; it would be our own engine work. Worth a session?
8. **What to export next.** The four houses, Elm's lab and the Route 46 gate are closed doors
   today (the debug door through Gold's house is the only one that opens). Elm's lab holds the
   starter scene, the largest script of the area. Continue with the lab, or stop at the round trip?
9. **The record on main.** You asked for the native decision and glossary terms to stay on the
   experiment branch, so nothing of this is on main. Confirm that main should not even carry a
   pointer to the branch.
10. **numpy.** `recomp/export_music.py` (loop detection) and the HeartGold music renderer use
    numpy, fetched by `uv` on first run. Acceptable as a tool dependency?
11. **Which route.** Importing the ROM hack's own ROM through the engine fork works (checkpoint
    6) and makes the per-map exporter unnecessary. Agree to make that the route, keep the exporter
    work as a record, and spend the next sessions on running the Theft and Reclamation mod on the
    imported game?
12. **The engine fork is public** (github.com/LouiOuigie/gen1recomp, branch `pokemontbd`), as
    forks of a public repository are. It contains no ROM data, only importer code. Fine to leave
    public?
13. **Lighting inside battles and the map-name frame** follow FireRed today. Leave as is?
