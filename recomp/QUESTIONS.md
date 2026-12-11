# Questions for the project owner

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
6. **Music: PokemonTBD's arrangement or HeartGold's.** See the comparison in the final report.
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
