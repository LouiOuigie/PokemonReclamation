# Johto: what is built, what is a placeholder, what waits

A living list, newest areas first. Update it in the same change that builds, replaces or defers something. Decisions that are hard to reverse go in `docs/adr/` instead.

**Playtest ROM.** Run `tools/reclamation.py build-playtest NAME` to write `roms/pokefirered-debug-playtest.gba` opening debug start NAME as soon as the ROM launches (with no argument, Oak’s Summons). Tell testers which scenario the build opens. Every debug start is a scenario, in story order, a scrolling list of seven at a time (the project owner's choice over a three-column grid, 2026-12-07) under **Start → Cheats → Scenarios**: Summons, Send-off, Violet, Azalea, Ilex, Route 34, Route 37, Ecruteak, Route 38, Mt. Mortar, Route 40, Dark Cave, Olivine, Route 42, Mahogany, Pryce Gym (`mahoganygym`: the hideout cleared, outside the Gym door, Pryce not yet fought; `tools/scenarios/pryce-gym.txt`), Radio Tower, Whirl Islands, Tin Tower, Ice Path, Blackthorn, Route 45, Route 27, Victory Rd, Johto League, Reclamation, Magnet Train, Rainbow Wing, Ho-Oh. Selecting one replaces the current run with the scenario’s party, items and story progress. `tools/scenarios/scenario-picker*.txt` check the menu; the starts from Pryce Gym on now also set what the hideout's last scene sets (the man in front of Mahogany's Gym gone, the hideout empty, its cameras off: before, he still blocked the Gym in every later start); on 2026-12-07 each of the then 19 picker entries matched its separate debug ROM's place, party and money (the Send-off ROM was older and still had nicknames on its whole team).

**Debug shortcut:** press R in the overworld to toggle the REPEL cheat. A success sound means on; a failure sound means off. The same setting appears under Start → Cheats. `tools/scenarios/repel-shortcut.txt` checks the toggle and menu.

**The whole journey:** debug start `summons` (`roms/pokefirered-debug-summons.gba`) begins outside the player's house in Pallet Town with Kanto done, as when the game is continued after the ELITE FOUR rematch's credits: OAK walks up, looks at the POKéDEX and leads the player to his lab for the Summons (see below), then FLY or walk to Vermilion for the Send-off and the Theft, then every built part of Johto in story order, with no step skipped (`tools/scenarios/summons.txt` plays it to Elm's lab). No story flag, item or trainer the other debug starts set is missing from real play: each is set by a game script too (checked 2026-12-06 by searching the scripts for every `FlagSet`, `VarSet`, `SetTrainerFlag` and `AddBagItem` in the debug starts). Not checked: playing every area back to back in one run.

**The Summons (remade 2026-12-10, the project owner's design).** Once the Kanto ELITE FOUR rematch's Champion is beaten (and the Summons not yet given) the Champion's room sets `VAR_MAP_SCENE_PALLET_TOWN_OAK` to 4. After the credits the game is continued outside the player's house, where OAK walks up as he does for the National Dex in FireRed and asks to see the POKéDEX. With 80 species owned he leads the player to his lab and tells them of JOHTO there (`FLAG_RECEIVED_JOHTO_SUMMONS`, OAK appears at Vermilion harbour). With fewer he says to come to the lab with 80; talking to him there then gives the Summons, as it did before this change. He walks up once per rematch won. Checks: `tools/scenarios/summons.txt` (the walk-up to the Theft) and `summons-after-rematch.txt` (the Champion's rematch, the Hall of Fame, the credits, CONTINUE, the walk-up). The under-80 answer and the lab's Summons after it were checked by hand in the emulator (the POKéDEX's owned flags cleared in memory), not by a saved scenario.

## The project owner's play-through notes of 2026-12-13 (being worked through)

- **Evolutions without trading.** KADABRA, MACHOKE, GRAVELER and HAUNTER evolve at level 42. The six items that evolve a POKéMON by trade in other games (KING'S ROCK, METAL COAT, DRAGON SCALE, UP-GRADE, DEEPSEATOOTH, DEEPSEASCALE) are used on it from the bag like an evolution stone, and are used up; they can still be held. Check: `tools/tests/check_trade_evolutions.py` (all twelve evolutions through the real bag menu, one level too low, and one POKéMON the item does nothing for).
- **WHITNEY**: CLEFAIRY 22, TEDDIURSA 23 (Fury Swipes, Lick, Leer, Scratch), MILTANK 24. Check: `tools/scenarios/whitney-teddiursa.txt`.
- CHUCK's "received TM01" no longer names the move. TEAM ROCKET disbanded "recently", not three years ago (PROF. ELM after the Theft, Violet City's POKéMON CENTER, Radio Tower 2F; issue #90). PROF. OAK's "three years ago" at Route 35's gate is about the POKéDEX and stays.
- **People beyond a map's edge.** The next map's people are loaded only when the player crosses into it, so anyone standing in sight of the seam popped up a step late (Route 40's trainers from Olivine). FireRed lists such people in the neighbour's map too, as a "clone" past its edge; nine people on six Johto seams now have one. `tools/reclamation.py lint` reports anyone in sight of a seam without one (FireRed itself misses one, on Six Island's Water Path). Check: `tools/scenarios/route40-people.txt`.
- **CHUCK's wife** went by KANTO's HM02 flag (Route 16), so after a real KANTO she never gave FLY. She has her own flag, `FLAG_GOT_HM02_FROM_CHUCKS_WIFE`. No other Johto gift shares a flag with a KANTO one, except the COIN CASE, a Key Item the Theft leaves. Check: `tools/scenarios/chucks-wife.txt`.
- **VS Seeker rematches.** The rematch table has 320 rows and its row number was kept in 8 bits (0-255), so the last 64 trainers, from the National Park on, gave some KANTO trainer's battle instead (SAILOR EUGENE: a BUG CATCHER's level 10 team). Fixed. A Johto trainer's rematch team is now also stronger than the first time (`GetJohtoRematchLevelBoost`): at least two levels, or as many as bring its best to four below the last Gym Leader's by the number of Johto badges (after the League, 56), evolving where the level allows. Check: `tools/tests/check_rematches.py`.
- **PROF. ELM's two gifts (the project owner, 2026-12-22: one at a time).** His aide hurries up to the player outside FALKNER's Gym once he is beaten and brings an EGG with TOGEPI in it, Crystal's Mystery Egg; with a full party he waits there until spoken to with room. The EXP. SHARE he used to bring is given by an aide in AZALEA's POKéMON CENTER, to anyone who speaks to him (the agent's choice of place and of no condition). The lines are the agent's. Checks: `tools/tests/check_leaf.py`, `tools/scenarios/violet-elms-egg.txt`. The scene itself (the project owner's, 2026-12-14): `VAR_MAP_SCENE_VIOLET_CITY` is 1 until he has come, 2 while GOLD waits at the south exit, 3 after. The item moves experience, it does not add any: a fight worth 55 to one POKéMON gives the fighter 27 and the holder 27. On trainer battles alone (`tools/exp_budget.py`) it turns one POKéMON at 55 by Jasmine into two at 44, while a team of six still averages 30 (#69 stays open; the project owner would rather add trainers or a side story than a boost to experience). Debug starts from Azalea on have it in the bag and both gifts marked as given (no TOGEPI in their teams).
- **Key Items stay with the player in the Theft** (the project owner, 2026-12-14), the Bicycle and the rods among them; TMs and HMs are all taken.
- **The Super Rod**, kept from KANTO, caught level 50 at Olivine and 60 from Route 42 to the Lake of Rage. Its catches are now about three levels above the strongest wild POKéMON around (the agent's rule): 33 at Olivine, 37 on Routes 40-41 and at Cianwood, 43 on Routes 42-43 and at the Lake, 50 in the Whirl Islands, 53 in the Ice Path (`FISHING_CAP` in `tools/reclamation.py`). The other rods are as they were.
- **BILL** in Ecruteak's POKéMON CENTER knows the player from KANTO and walks out by the door, round the player if need be. Check: `tools/scenarios/ecruteak-bill.txt`.
- **The Olivine Lighthouse's pits** drop the player as FireRed's holes do (`warphole`). **Door mats:** thirteen Johto doors (the Underground's two houses, three Marts, KURT's house, the Game Corner, six gates) put the player beside the mat; they land on it now, and `tools/reclamation.py lint` checks for it. Check of both: `tools/scenarios/lighthouse-fall.txt`.
- **The agent's choices below were reviewed and kept by the project owner on 2026-12-15** (fifteen in all: where and how often the new wild POKéMON appear, the Game Corner's LARVITAR, the store stock, TIM's and MIKE's trades, trade items used from the bag, BELDUM for the Unown-dex, the starter Eggs' badge counts, the rematch and Super Rod levels, which indoor trainers rematch, and the Dark Cave's details). Two came with additions, also kept: the 4F sells the SUN STONE, and the 5F TM06 TOXIC, TM07 HAIL and TM08 BULK UP. HYPER BEAM, GIGA DRAIN, THUNDERBOLT and BRICK BREAK stay out of the stores, to be given as rewards later (not placed yet).
- **Added from the notes, 2026-12-14** (where, how often and which TMs were the agent's choices). Wild: HOUNDOUR 10% in the Burned Tower 1F and on Route 37 (22-24), MURKROW 10% on Routes 38 and 39 (25-27), LARVITAR 5% in Mt. Mortar 1F inside (27-28) and on Route 45 (43); `EXTRA_WILD` in `tools/reclamation.py` keeps them when a table is regenerated. Goldenrod: the Game Corner's LARVITAR (level 22, 2,800 coins, as Celadon's DRATINI); the Department Store's 4F also sells the FIRE, THUNDER, WATER and LEAF STONES, its 5F also TM03, 05, 09, 16, 18, 32 and 43, which are found nowhere else in Johto (and since 2026-12-15 the SUN STONE on 4F, TM06, 07 and 08 on 5F). Still nowhere in Johto: TM15, 24, 49 (TM19 is on MT. MORTAR's 2F since 2026-12-22) (TM42 is in the Dark Cave since 2026-12-15; TM31 BRICK BREAK on the Department Store's 5F since 2026-12-22, the agent's choice of place, 3,000 as in CELADON). Cianwood: the photographer trades his CHINCHOU "FLASH" for a TENTACOOL; the Poke Seer gives TM29 PSYCHIC. Check: `tools/tests/check_notes_additions.py`.
- **Trades give Gen 2 or 3 POKéMON** (the project owner's rule, 2026-12-14; species other than Kyle's are the agent's choices). KYLE in Violet trades the PHANPY TRUNKS for a BELLSPROUT (Crystal: the ONIX ROCKY); TIM in Olivine an ELEKID, still VOLTY, for a KRABBY (Crystal: VOLTORB); MIKE is back on Goldenrod's Department Store 5F, a MAKUHITA MUSCLE holding a SITRUS BERRY for an ABRA (Crystal: a MACHOP holding a GOLD BERRY). EMY's BAGON and the Cianwood photographer's CHINCHOU already fit.
- **The Goldenrod friendship rater** says Gen 3's seven lines (Emerald's Verdanturf rater), from "simply detests you" at 0 to "adores you" at 255; two lines are rewrapped to fit FireRed's text box.
- **The VS SEEKER works indoors and in caves**, but not in a Gym (any of the 17 Gym maps: "This isn't the time to use that!"). Johto's indoor and cave trainers are rematches now: Sprout Tower (not ELDER LI), Union Cave, the Goldenrod Underground tunnel, the Dance Theater, Dragon's Den and Victory Road; the Lighthouse's already were. (2026-12-16: these 38 trainers said yes to the VS SEEKER but their scripts never started the rematch, as the project owner found with NADIA; they do now. `tools/reclamation.py lint` reports such a trainer; checks: `tools/tests/check_rematches.py`, all 38, and `tools/scenarios/victory-road-vs-seeker.txt`.) Not GOLD, SILVER, the Rockets, the Wise Trio, HANK or KIYO. KANTO's indoor trainers are left without rematches, as in FireRed.
- **The Unown-dex prize.** Each UNOWN letter A-Z caught is recorded (`VAR_UNOWN_CAUGHT_A_TO_P`, `VAR_UNOWN_CAUGHT_Q_TO_Z`; special `CountCaughtUnown`); the third scientist in the Ruins of Alph's research center says how many of the 26 are caught and gives a BELDUM, level 20, for all of them (`FLAG_GOT_UNOWN_PRIZE`; BELDUM over CLAYDOL and the level are the agent's choices). Letters caught before this change are not counted. Check: `tools/scenarios/unown-prize.txt`.
- **The other starters (LC notes, the project owner's choice of Day Care Eggs, 2026-12-15).** The Route 34 Day-Care Man (indoors, or outside while a Day Care Egg waits) gives an Egg of each starter the player didn't pick: the two JOHTO ones "from PROF. ELM" at 2 and 4 JOHTO badges, then the two KANTO ones "from PROF. OAK" at 6 and 8 (special `GetDueStarterEgg` in `src/daycare.c`, `VAR_STARTER_EGGS_GIVEN` 0-4). With a full party he says to make room and gives it next time; talking again after an Egg gives the Day Care's usual lines. The Eggs hatch at level 5 after the species' usual steps. The order and the badge counts are the agent's choices. The HOENN starters are not given. Check: `tools/scenarios/starter-eggs.txt`. Not checked: an Egg hatching.
- **Over-levelled detours.** Crystal has one: Psychic NATHAN's GIRAFARIG, level 26, at the Ruins of Alph (ours: 30, Crystal's +4, kept). The Goldenrod Underground's four tunnel trainers were not: Crystal's are 7-12, ours were set at the Radio Tower arc's 37-40 though the tunnel is open from the first visit. They are now Crystal's teams at +8 like the rest of Goldenrod (GRIMER 19 x2; MAGNEMITE 15, VOLTORB 19, MAGNEMITE 15, MAGNEMITE 17; LICKITUNG 20; SLOWPOKE 18 x2), and their VS SEEKER rematches climb with the badges.
- Check of the five above: `tools/tests/check_notes_batch2.py` (after `build-playtest route34`).
- **The project owner's three later notes (2026-12-15).** (31) **A smashed ROCK SMASH rock came back** as soon as it scrolled off screen: the Ice Path B3F's rock and the Dark Cave's four had no flag, so `removeobject` could not keep them hidden. They have temporary flags now (they return on re-entering the map, as FireRed's do), and `tools/reclamation.py lint` reports a rock or cut tree without a flag. Check: `tools/scenarios/dark-cave.txt` (smash, walk 12 rows away and back through the rock's cell; without the flags the walk stops at the rock). (32) **PROF. ELM** asks after the GYM challenge from the 1st JOHTO badge to the 7th, instead of still sending the player to VIOLET CITY (the agent's lines); with all eight JOHTO badges he tells the player to go to the INDIGO PLATEAU (SURF east along Route 27, Tohjo Falls, Route 26, Victory Road); after the JOHTO LEAGUE is won he congratulates the CHAMPION without calling New Bark the player's home town (the agent's lines; the project owner's correction, 2026-12-15). Check: `tools/scenarios/elm-league.txt`. (33) **The freeze surfing from New Bark Town toward Tohjo Falls** was the roaming beasts' endless draw, fixed on 2026-12-13 (see the bug fixes below); `tools/scenarios/roamer-dead-end.txt` crosses into Route 27 on today's build.

## The title screen: POKéMON RECLAMATION (built 2026-12-22)

- The game is named **POKéMON RECLAMATION** (the project owner, 2026-12-22). The title screen shows FireRed's POKéMON logo over RECLAMATION in FireRed's own grey lettering style, a purple band and gold bars in place of teal and red, and FireRed's flames, their fade recoloured to the purple.
- Built by `tools/reclamation.py gen title_screen` (`tools/gen/titlescreen.py`, sources in `tools/gen/title/`); checked by `tools/tests/check_title_screen.py`; clip scenario `tools/scenarios/title-screen.txt` (run on the normal ROM: debug ROMs skip the intro and title).
- CHARIZARD stays as the title's POKéMON, and the screen stays as built (the project owner, 2026-12-22). **Left as FireRed's:** the copyright line and the ROM's internal name (`POKEMON FIRE`, code `BPRE`, which emulators use to pick the save type) are FireRed's; text inside the game that says FireRed is unchanged.

## PROF. OAK's last battle (stages 1 to 6 built, 2026-12-21)

- Built: after the credits (`VAR_MASTERS_LEAGUE` 6) OAK in his LAB asks the player to battle; nobody points to it, and the RAINBOW WING comes first. BLASTOISE, DRAGONITE, MAGNETON, METAGROSS, SNORLAX and MEW, 94 to 100, MEW always last; no items from the BAG on either side; no "Will you switch?" offer; RED's battle theme from Crystal with the Game Boy Color's sound (since 2026-12-21; Red and Blue's Champion theme with the Game Boy's sound went to BLUE's battle on MT. SILVER). The first win brings JIRACHI, level 70; rematches without limit, MEW's moves varying. Design, decisions and measurements: `docs/oak-battle-plan.md`.
- OAK's own AI, so far (`src/oak_ai.c`): he remembers the moves each of the player's POKéMON has shown chooses his replacement for a fainted one by them, and calls back a POKéMON that is losing when another stands clearly better. He chooses his own moves. Since 2026-12-21 he reads the player (does the attack he fears come? is a POKéMON about to fall called back?), varies between moves worth about the same, and brings another POKéMON when nothing has worked for four turns. Deferred: stage 7 there (tuning).

## The Johto League (built 2026-12-09)

ADR 0009's League: its members, teams, levels and items are as decided there. Choices made with the project owner on 2026-12-09 are marked.

**Built:**
- The Plateau's POKéMON CENTER door is a dynamic warp: Kanto's League, or while the Lockout lasts the Johto League. The Johto League is six maps of its own (`tools/reclamation.py gen johto_league`, `tools/gen/johtoleague.py`), so Kanto's rooms and scripts are untouched.
- The rooms (the project owner's choice): WILL's is a platform over a violet pool; DORI's a garden after Koga's in Crystal (grass, flowers and round bushes either side of a stone court); ANDREW's is Bruno's FireRed room as it is; KAREN's a walkway over a dark pit after hers in Crystal. Will's was not specified: the agent made it after his in Crystal for consistency. The three new rooms are FireRed's League room three rows deeper, drawn with gTileset_JohtoLeague: a copy of FireRed's League tileset with its own palettes and the outdoor grass, flowers, bush and water added. The Champion's room and the Hall of Fame are FireRed's layouts.
- WILL (XATU 54 ... ESPEON 57), DORI (VICTREEBEL 55 ... VENUSAUR 58), ANDREW (FEAROW 56 ... URSARING 59), KAREN (UMBREON 57 ... HOUNDOOM 60), then Champion SILVER (SNEASEL 59 ... and at 63 the HOENN starter that beats the player's JOHTO starter): ADR 0009's teams, moves and held items, two FULL RESTOREs each. Trainer ids 1068-1074. The four ELITE FOUR members have five POKéMON each, SILVER six, and the four's first teams are Gen 1 and 2 only (the project owner, 2026-12-10; the teams are in ADR 0009); their rematch teams are still six.
- Each battle opens with FireRed's League mugshot transition showing the member's own portrait (Will and Karen: HeartGold's; Silver: his own).
- After SILVER (the project owner's choices): PROF. OAK walks in, as in FireRed, and leads the player to the Hall of Fame; the team is recorded; no credits follow. The player comes out in the Plateau's POKéMON CENTER, FLAG_BEAT_JOHTO_LEAGUE set, and may challenge the League again (the same teams).
- The League's progress flags are FireRed's (FLAG_DEFEATED_LORELEI, BRUNO, AGATHA, LANCE, CHAMP and VAR_MAP_SCENE_POKEMON_LEAGUE), reset by a whiteout and by the Hall of Fame for either League.
- Playtest scenario `league` (JOHTO LEAGUE in the picker): as `victoryroad`, the team at 56-59, GOLD beaten, ten FULL RESTOREs and five REVIVEs, in the Center below the League door. `tools/scenarios/johto-league.txt` plays the whole League with the 1-HIT KO cheat; `johto-league-will.txt` is the first room for a clip.

**Closed or placeholder:**
- DORI and ANDREW have their own portraits and walking sprites (art from pokefirered-tbd pull request 9, wired in 2026-12-10; the art's files call ANDREW 'andy'). The two walking sprites share one palette in the special NPC palette slot, as MAX's does, so neither can stand on a map with MAX or another special-palette sprite. The pull request's paired portrait (dori_and_andy_front_pic.png) is not used. WILL and KAREN walk as the COOLTRAINER and the BEAUTY (their portraits are their own). Check: `tools/scenarios/johto-league-dori-andrew.txt`.
- Every line spoken in the League is the agent's; the project owner finds them fine as they are (2026-12-22).
- The Reclamation follows the first Hall of Fame (see The Reclamation). HO-OH follows the Reclamation (see The RAINBOW WING and HO-OH). The VS Seeker's fifth step is built (2026-12-22): once the Reclamation is won, a Johto trainer's rematch team has its strongest at 65 (56 after the Johto League), nine levels up like the League's own rematch teams. It rises further with the Masters League, so Johto is a place to train for MT. SILVER (the project owner's request, 2026-12-22): 78 once KANTO's eight Leaders are beaten at full strength, 84 once Champion GOLD is (MT. SILVER's trainers are 85 to 90), 90 for a POKéMON MASTER. The levels are the agent's choices; `GetJohtoRematchLevelBoost`, checked by `tools/tests/check_rematches.py --story`.
- Lance is away from the League hunting MAX, and meets the player in the Center afterwards (see The Reclamation).
- Champion SILVER's battle plays Crystal's Champion theme, LANCE's and RED's, on FireRed's Champion-battle instruments (MUS_VS_JOHTO_CHAMPION; `tools/reclamation.py music ... --profile firered-championbattle`: trumpet and overdrive guitar lead, distortion guitar and strings, square bass; Crystal's song has no drums): the project owner asked for it on 2026-12-09. His earlier battles keep the rival theme. Scenario `johto-league-champion-music.txt`. The project owner heard it on 2026-12-22 and asked for drums in the style of FireRed's Champion battle: a drum part written for this project (`CHAMPION_DRUMS` in `tools/crystal_music.py`: that song's kit, noise hats and crashes; a syncopated kick under a snare on beats 2 and 4, a crash at each section, rolls and tom runs at the ends of phrases). Measured in a recording of the battle: the share of the sound below 120 Hz went from 0.6% to 20% (the kick), nothing clips. OAK's battle, the same tune with the Game Boy's sound, has no drums. The project owner heard the drums and approved them (2026-12-22).
- The rooms' music is FireRed's (Gym, Gym, Bruno's room's, Victory Road's); the battle backgrounds are Lorelei's, Lance's, Bruno's and Agatha's.

**The rematch and the attendant's question (built 2026-12-09, the project owner's decisions):**
- Once both Leagues are open (the Lockout over and the Johto League won once), the attendant beside the League door asks "Which ELITE FOUR will you face?" (she does not call the player CHAMPION: beyond the ELITE FOUR there is a Champion still to beat; the project owner, 2026-12-09) with the choices JOHTO and KANTO, and the door (the Center's dynamic warp) leads there. She asks when spoken to and the first time the player steps up to the door on each visit; on entering the Center the door leads to KANTO's. Before the Reclamation she says her usual line and the door leads to the Johto League (ADR 0011).
- Once the Reclamation is won (the Lockout over), the Johto League's five field rematch teams at levels 63 to 73; challenged again before that, they field the first teams (the project owner, 2026-12-09): WILL's weakest 63, Champion SILVER's ace 73 (trainers 1075-1081). They are the first run's teams nine levels higher (SILVER's ace ten), same POKéMON, moves and items: first a stand-in, kept as they are by the project owner (2026-12-22).
- A rematch win ends as the first does: OAK, the Hall of Fame, and back in the Plateau's POKéMON CENTER with no credits (told by the Johto League's own Hall of Fame map, not by the Lockout).
- Check: `tools/scenarios/league-choice.txt` (the question, JOHTO, WILL's XATU at 63, SILVER's ace at 73, the Hall of Fame and the Center, then KANTO and Lorelei's room).

**Not checked in play:** every battle was won with the 1-HIT KO cheat, against SILVER's SWAMPERT team only: the teams' strength, the AI's use of its moves and items, and losing part-way (the whiteout back to the Plateau) are untested. The Kanto campaign's door was checked to lead to Lorelei's room with the Lockout flag cleared; a Kanto League run was not played.

## The League's gate, Victory Road and the Indigo Plateau (built 2026-12-08)

Designed with the project owner on 2026-12-08 (ADR 0011; GLOSSARY, Lockout).

**Built:**
- The reception gate (`tools/reclamation.py gen victory_road_gate`, `tools/gen/victoryroad.py`): on Route 26 FireRed's north-south gate building, its door a row below Crystal's (the route sign moved to (10,8)); inside, FireRed's own League gate room a column wider each side, with an east doorway. The officer checks for the eight Johto badges as the player first walks in (the room is too open for Crystal's one trigger cell). The east door (Route 22, Viridian) has an officer in front who turns the player back, until the Reclamation. There is no west door (Crystal's leads to Mt. Silver).
- Victory Road (`gen victory_road_johto`, map `VictoryRoad_Johto`): Crystal's cave, one map of three levels joined by ladders with a pit from the top level, drawn as the Union Cave with a cell of rock all round (Crystal (x, y) is our (x + 1, y + 1)). No Strength boulders. Crystal's five items (TM26 EARTHQUAKE by the pit, MAX REVIVE, FULL RESTORE, FULL HEAL, HP UP), its two hidden items, wild POKéMON at Crystal's +17 (49-57). FireRed's Victory Road theme.
- Seven trainers of our own (Crystal has none; ADR 0009's step), default moves: VINCE (MACHAMP 54, RHYDON 55), TESSA (FLAREON 54, VAPOREON 54, JOLTEON 55), ROWAN (HITMONTOP 54, PRIMEAPE 54, HITMONLEE 55), OSWIN (HYPNO 54, XATU 54, ALAKAZAM 56), MARCUS (SKARMORY 55, LANTURN 55, HOUNDOOM 56), NADIA (MILTANK 54, DONPHAN 55, MISDREAVUS 55, SCIZOR 56), OSCAR (GOLEM 55, STEELIX 55, PILOSWINE 56). Their lines are the agent's. To be adjusted after play.
- Trainers and one-cell passages (issue #72, 2026-12-13). A trainer stays where the battle leaves them: where they stand, or as far along their line of sight as they walked to meet the player (until the map is loaded again). VINCE stood on (8,57), the one cell joining the cave's upper west part and its ladder to the rest, and sealed the way to the League after his battle; he now stands at (6,58) looking up at (6,57), which every walk to the ladder crosses. `tools/reclamation.py lint` now reports any trainer who stands on, or can walk onto, the only cell between two exits; over every map of the game it found three more, each given a sight of one cell so they never leave their place: MIKEY (Route 30; he walked down onto the gap at (7,25)), MEGAN (Route 27) and OSCAR (Victory Road). Checks: `tools/scenarios/victory-road-vince.txt` and `route30-mikey.txt` (both blocks were first reproduced in the emulator on a build from before the fixes); MEGAN and OSCAR are checked by the lint rule only.
- Step triggers that froze the game (issue #70, 2026-12-13). A step trigger's script starts while the player's step is still finishing; if it ends without `lock`, a release, moving the player or changing its own variable, the step never finishes, the trigger fires again every frame and the player cannot move. Four triggers had such a do-nothing path, all reproduced in the emulator on a build from before the fix: the Burned Tower's basement (10,6) on any visit after the beasts have fled (the project owner took the ladder down first, then battled SILVER and fell onto it); its 1F (11,9) after SILVER's battle and (10,9) before it; and Route 42 (24,14) before SUICUNE is seen in Cianwood. Each now releases. `tools/reclamation.py lint` reports any such path (it follows `goto` within the map's scripts; FireRed's own 400 maps have none). Check: `tools/scenarios/burned-tower-revisit.txt`. The tower's ladder (1F (7,15)) is plain floor until SILVER is beaten (the project owner, 2026-12-14): Crystal leaves it open, which let the player reach the beasts, and so open MORTY's Gym, without battling him. Check: `tools/scenarios/burned-tower-ladder.txt`.
- The roaming beasts hung the game on a map change (issues #71 and #73, 2026-12-13). On every map change each beast draws a neighbouring route, never the map the player was on two changes ago; the code drew again until a neighbour fitted. Routes 39, 43 and 46 have one neighbour each, so with a beast there and the player two maps past that neighbour the draw never ended and the game stopped inside the map change (the map already changed, the player's coordinates not yet). Route 29 -> New Bark Town -> Route 27 with a beast on Route 46 is the case an automated playtest hit three times; reproduced in the emulator on a build from before the fix. The beast now goes to its one neighbour when there is no other. Check: `tools/scenarios/roamer-dead-end.txt`. Confirmed from the playtest's four frozen saves: three on Route 27 with a beast on Route 46 and the player's map two changes back Route 29, and the Route 38 one (#73) with a beast on Route 43 and that map Route 42 (docs/playtest-2026-12/review.md).
- GOLD's fourth battle, where Crystal has Silver's (the project owner's choice: Silver is the Champion): he catches the player up below the north mouth, battles, and walks out ahead. Two FULL RESTOREs. UMBREON 54 @LEFTOVERS (Faint Attack, Confuse Ray, Moonlight, Toxic), PIDGEOT 54 @SHARP BEAK (Aerial Ace, Steel Wing, Quick Attack, FeatherDance), SUDOWOODO 55 @HARD STONE (Rock Slide, Earthquake, Brick Break, Faint Attack), HERACROSS 55 @SILVERPOWDER (Megahorn, Brick Break, Earthquake, Swords Dance), POLITOED 56 @KING'S ROCK (Surf, Ice Beam, Hypnosis, Psychic), and his starter's final form 57 @SITRUS BERRY: FERALIGATR (Surf, Crunch, Earthquake, Ice Beam), MEGANIUM (Razor Leaf, Earthquake, Body Slam, Synthesis) or TYPHLOSION (Flamethrower, Earthquake, Swift, Quick Attack). He says his AIPOM stayed home.
- The cave's north mouth is its own (`gen plateau_mouth`, the project owner's idea and place): a door in the rock face right of the Plateau's steps, Route 23 (15,0). Route 23's layout is FireRed's unchanged: the map's script draws the door on loading while the Lockout lasts (and once VAR_KANTO_OPEN is set), so the Kanto campaign has plain rock there. The Plateau's script draws it too, at its (15,20), so it is there when the player FLIES in and walks down (the project owner found it missing, 2026-12-16; check: `tools/scenarios/plateau-mouth.txt`). FireRed's cave door (18,28) stays Kanto's; while the Lockout lasts a guard stands in front of it (Route 23's script shows him only then).
- The Indigo Plateau is FireRed's (one Plateau for both campaigns). During the Lockout GOLD stands left of the League door in its POKéMON CENTER wishing the player luck, once he has battled.
- FLY: while the Lockout lasts the map is always Johto's. The Plateau is a FLY point at its east edge once reached from Johto (FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO).
- Playtest scenario `victoryroad` (VICTORY RD in the picker): as `route27`, the team at 54-57, on Route 26 below the gate. `tools/scenarios/victory-road-gate.txt` and `victory-road.txt` play it.

**Closed or placeholder:**
- The Reclamation's place in the story: next.
- (Done 2026-12-21, see the next line.) ~~The gate's east door has no destination.~~
- **The gates joined (2026-12-21, the project owner's request).** JOHTO's gate's east doorway leads into KANTO's League gate on Route 22 (`Route22_NorthEntrance`), which got a west doorway (`tools/reclamation.py gen kanto_league_gate`; the room is a column wider on the west, so FireRed's cells are one to the right). So KANTO's gate, JOHTO's gate and ROUTE 28 (MT. SILVER) are one walk. Until KANTO is open again (`VAR_KANTO_OPEN`) the map's script draws wall over KANTO's doorway, and the Kanto campaign sees FireRed's room; JOHTO's east officer leaves at the same moment, as before. The west door to ROUTE 28 still opens only once GOLD is beaten as CHAMPION. The agent's choice: door to door between the two rooms, with nothing added to Route 22 outside (Crystal has one room with four doors; ours are two rooms). Kept by the project owner on 2026-12-22. Check: `tools/tests/check_league_gates.py`; clip scenario `tools/scenarios/league-gates.txt`.

**Not checked in play:** the walk through the cave (the ladders, the pit, the seven trainers, the items); GOLD's battle was won with the one-hit cheat, against his FERALIGATR team only; the badge refusal; the Kanto campaign's Plateau before the Theft (the changes are all behind the Lockout flag).

## Routes 27 and 26 and Tohjo Falls (built 2026-12-08)

**Built:**
- New Bark Town's pond now runs out through the trees to the town's east edge (rows 8-10), and the town connects to Route 27 there: SURF east from the pond.
- Route 27 (`tools/reclamation.py gen route27`, `tools/gen/route27.py`): Crystal's map cell for cell, drawn like the other Johto routes (trees for its mountains: the rock walls are Routes 45 and 46's only). Tohjo Falls' two mouths are rock mounds with a door, as the Ice Path's. Crystal's six trainers at Crystal's +19 (49-55), evolved where the level allows (the EXEGGCUTEs are EXEGGUTOR; MEGAN keeps her BULBASAUR and IVYSAUR, which her speech is about); JOSE and REENA are VS Seeker rematches. The RARE CANDY (surfed to from the west shore) and TM22 SOLARBEAM behind the whirlpool, with JOSE. The project owner confirmed the levels and MEGAN's line on 2026-12-08. The Sandstorm house (TM37 for a lead POKéMON with friendship 150 or more) stands a cell west of Crystal's, clear of the east mound.
- The fisherman's scene: Crystal's "your first step into KANTO", ending "…Huh? You're from KANTO? Then welcome home, I guess!" (the agent's addition). FireRed runs no trigger for the step off a surfing POKéMON onto land, so the scene starts on the first step taken from the shore cells (VAR_MAP_SCENE_ROUTE27).
- Tohjo Falls (`gen tohjo_falls`): Crystal's cave, drawn as the Union Cave; SURF across, WATERFALL up the west fall (needs the RISINGBADGE), down the east fall and out into Kanto. The MOON STONE. `unioncave.cave_floor` has a `climb` option for it.
- Route 26 (`gen route26`): Crystal's map; six trainers at +19 (49-55; JOYCE's PIKACHU is RAICHU); GAVEN and BETH are VS Seeker rematches; the MAX ELIXIR; the heal house (the teacher heals the party); the Day-of-the-Week Siblings' house (the note is read from the table). The Siblings' house would shut the grass path beside it (our houses are four rows tall, Crystal's two), so the path runs round through two tree blocks.
- Music: Crystal's Route 26 theme on FireRed's instruments (MUS_ROUTE26; `tools/reclamation.py music ... --profile firered-route26`, Route 36's band: trumpet, strings, square bass, marching snare), on both routes: the project owner asked for it on 2026-12-08. The project owner has heard it and it sounds good (2026-12-22).
- Wild POKéMON: Routes 26 and 27 at Crystal's +18 (46-50), Tohjo Falls at +26 (46-50); fishing capped at 48. `tools/reclamation.py encounters` now also reads Crystal's Kanto tables.
- Both routes are bigger than Crystal's by eight cells of sea (below both, and east of Route 26): the border beyond is trees, and this keeps it off the screen where the sea runs to the edge.
- Town Map: Route 27 is the road cell east of New Bark Town on Johto's map; Tohjo Falls and Route 26 only name themselves on entering (they share that cell).
- Playtest scenario `route27` (ROUTE 27 in the picker): as `route45`, the team two levels higher (52-55), POLIWRATH with WATERFALL, the lead TYPHLOSION at full friendship, in New Bark Town beside the pond. `tools/scenarios/route27.txt` plays it: the fisherman, Tohjo Falls up and down, MEGAN's battle, TM37, the seam onto Route 26, the heal house, the note, the gate's door.

**Closed or placeholder:**
- Tohjo Falls plays the Union Cave's theme, as in Crystal.
- Crystal's fruit tree on Route 26 is left out (it is under the heal house). No phone gifts (JOSE's STAR PIECE).
- (Done 2026-12-22.) ELM's MASTER BALL: Crystal has him phone once CLAIR's badge is won; here (no phone) he gives it the next time the player speaks to him in his lab, before his usual words, with Crystal's lines. With no room in the BAG he offers it again later.

**Not checked in play:** eleven of the twelve trainer battles, the whirlpool on Route 27 (TM22, JOSE), the items, the VS Seeker rematches, wild encounters, the walk up Route 26 (the generator checks that the gate is reached on foot from Route 27 without hopping a ledge), the Sandstorm house's refusal for a low-friendship lead.

## Routes 45 and 46 (built 2026-12-07)

**Built:**
- Route 45 (`tools/reclamation.py gen route45`, `tools/gen/route45.py`): Crystal's mountain road south from Blackthorn (now connected), 20x90, its ledges as ledges, and its mountain as General's rock plateau, Route 10's (`rock_walls`: the project owner chose it over trees from a side-by-side picture; Route 44 and Blackthorn keep their trees, and Blackthorn's bottom row of trees ends whole above Route 45's rock). One-way, as in Crystal: down the ledges to the pond, round its foot and west onto Route 46. Crystal's eight trainers at Crystal's +20 (44-50; the project owner chose three below +23, and evolved Pokémon where the level allows: MACHOKE, GRAVELER, DUGTRIO, AZUMARILL, BLASTOISE): Hikers ERIK, MICHAEL, PARRY (a VS Seeker rematch, as Crystal's phone rematch) and TIMOTHY, Black Belt KENJI, Cooltrainers RYAN and KELLY, Camper QUENTIN (talked to, as in Crystal). Items: NUGGET, REVIVE, ELIXIR, MAX POTION; a hidden PP UP in the pond. Wild Pokémon at +23 (GRAVELER, GEODUDE, GLIGAR, PHANPY, TEDDIURSA, SKARMORY, DONPHAN; the pond's fishing capped at 48).
- Route 46 is redrawn from Crystal's map (`gen route46`; before, an early hand-drawn layout that did not match Crystal's cells), so its east edge meets Route 45's foot (Route 46's y 0 is Route 45's y 72). Its upper half, above the one-way ledges, is now reached. Its three trainers there are raised to Clair's range (Crystal +32, evolved: BAILEY's five GRAVELER 45, TED's PRIMEAPE 49, ERIN's two RAPIDASH 48; ERIN is a VS Seeker rematch). New: the X SPEED. The Route 29 gate building stands whole on the map (six rows more than Crystal's), entry at Crystal's cells. Its grass, below the ledges, keeps its early wild Pokémon.
- Playtest scenario `route45` (ROUTE 45 in the picker): as `blackthorn`, plus Clair beaten and the elder's test passed (RISINGBADGE, TM02), at Blackthorn's south edge. `tools/scenarios/route45.txt` walks both routes down to the Route 29 gate.

**Closed or placeholder:**
- The Dark Cave's mouths on Route 45 and Route 46 open since 2026-12-15 (see the Dark Cave below).
- Left out: Kenji's and Parry's phone calls and gifts, Erin's phone gift; the three fruit trees are bushes (Route 46's two say so when read).

## The Dark Cave (built 2026-12-15, the LC notes)

**Built:**
- Crystal's two maps cell for cell (`tools/reclamation.py gen dark_cave`, `tools/gen/darkcave.py`), drawn as the Union Cave is. The Violet entrance: Route 31's mouth (36,5) opens on a small pocket and the lake's west shore; SURF (from the FOGBADGE) crosses the lake to the cave door up to the Blackthorn entrance and to the south shore, then through ROCK SMASH rocks to Route 46's mouth (14,5). The Blackthorn entrance: Route 45's mouth (2,5), and one-way ledges down to the door into the Violet entrance; from the Violet side it is a pocket (Crystal's layout; the lint's dead-end report for it is marked intended). Crystal fills the Violet entrance's empty south-west with floor-coloured blocks: here it is rock.
- Items at Crystal's cells: POTION, FULL HEAL, HYPER POTION, DIRE HIT, the hidden ELIXIR; REVIVE and TM42 FACADE (Crystal's TM13 SNORE is no TM in FireRed and our TM13 is Pryce's ICE BEAM; FACADE is the agent's choice). Crystal's four ROCK SMASH rocks. The man in BLACKGLASSES (FireRed's ROCKER sprite) gives a pair once (`FLAG_GOT_BLACKGLASSES`).
- Wild Pokémon: the Violet entrance at Route 31's +2 (GEODUDE, ZUBAT 4-6, DUNSPARCE 6, TEDDIURSA 4; fishing capped at 15), the Blackthorn entrance at Route 45's +23 (43-53). Music: Crystal's Dark Cave. Town Map: DARK CAVE east of Route 31.
- Playtest scenario `darkcave` (DARK CAVE in the picker): as `route40` (FOGBADGE, SURF; the POLIWHIRL also knows ROCK SMASH), on Route 31 in front of the mouth. Check: `tools/scenarios/dark-cave.txt` (every door both ways, the BLACKGLASSES, a ROCK SMASH rock).

**Placeholder or left out:**
- Lit, like every Johto cave here (Crystal's needs FLASH).
- With SURF (the FOGBADGE) the player can cross from Route 31 to Route 46's upper half, whose three trainers are at Clair's levels (45-49); in Crystal they are early trainers. Kept at Clair's levels, an optional danger for a player who surfs there early (the project owner's choice, 2026-12-15, over lowering them to FOGBADGE levels or blocking the crossing).

**Not checked in play:** surfing across the lake, the items, wild encounters.

## Blackthorn City, Clair's Gym and the Dragon's Den (built 2026-12-06, Den 2026-12-07)

**Built:**
- Blackthorn City (`tools/reclamation.py gen blackthorn`, `tools/gen/blackthorn.py`): Crystal's terrain read by `sea_plan` (the pond is surfable), General + Viridian tilesets, FireRed's building stamps at Crystal's doors (Gym, Pokémon Center, Mart, the Dragon-speech house, Emy's house, the Move Deleter's house). The Ice Path's exit and Blackthorn's Ice Path door now lead to each other. Crystal's townspeople and signs; the Super Nerd who blocks the Gym steps aside once the Radio Tower is cleared. FLY point, heal location and Town Map entry. SANTOS (Crystal's Saturday sibling, here every day, a SPELL TAG once), the DRATINI pet in the Dragon-speech house (our own overworld sprite, `gen dratini_sprite`), the pond's wild Pokémon (surfing and fishing at +23, the SUPER ROD capped at 48 by `FISHING_CAP` in `tools/reclamation.py`).
- Clair's Gym (`gen blackthorn_gym`, tiles by `gen blackthorn_gym_tiles`): Crystal's two floors cell for cell. Our own lava, sunk-rock, block and hole tiles in Pewter Gym's tileset (palette 7). Crystal's puzzle: three of 2F's six STRENGTH boulders drop through holes and fill 1F's lava (`FLAG_HIDE_BLACKTHORN_GYM_BOULDER_1-3`, the 1F map's ON_LOAD script draws the sunk rock). Crystal's five Cooltrainers at Crystal's +15 (49-52, the project owner's choice 2026-12-07).
- Clair (the project owner's team): GYARADOS 50 (DRAGON DANCE, HYDRO PUMP, EARTHQUAKE, DOUBLE-EDGE), DRAGONAIR 50 (THUNDER WAVE, SURF, SLAM, DRAGONBREATH), DRAGONAIR 51 @ QUICK CLAW (THUNDERBOLT, ICE BEAM, DRAGONBREATH, AGILITY), MILOTIC 52 @ LEFTOVERS (SURF, ICE BEAM, RECOVER, TOXIC), KINGDRA 53 @ DRAGON FANG (SURF, DRAGONBREATH, ICE BEAM, SMOKESCREEN) sent out last; two FULL RESTOREs. Her overworld sprite (`gen clair_sprite`, the project owner's pick of three 2026-12-07) is FireRed's LORELEI without the glasses in the npc_pink palette: an ice-blue ponytail and a navy suit. As in Crystal, beaten she won't give the badge: she sends the player to the Dragon's Den, and the old man in front of it steps away (`FLAG_HIDE_BLACKTHORN_CITY_GRAMPS`). Once the player has the badge, talking to her gives TM02 DRAGON CLAW (Crystal's TM24 DRAGONBREATH has no TM in FireRed).
- The Dragon's Den (`tools/reclamation.py gen dragons_den`, `tools/gen/dragonsden.py`): reached by surfing Blackthorn's pond to a rock mound with a door. 1F is Crystal's two rooms and ladder; B1F is Crystal's dark lake drawn as a cave (General + Cave): its buoys and whirlpool are open water, its trees rock, the shrine's door an opening in a block of rock. Crystal's trainers at +15: Cooltrainers DARIN (DRAGONAIR 52) and CARA (HORSEA 48 ×2, SEADRA 50), Twins LEA & PIA (a double battle, DRATINI 50 ×2). Once the RISINGBADGE is won, Silver trains on the shrine's island (every day; Crystal's Tuesdays and Thursdays, the project owner's choice 2026-12-07) and won't battle yet. Items: DRAGON FANG, CALCIUM, MAX ELIXIR; hidden REVIVE, MAX POTION, MAX ELIXIR. Wild Pokémon at +23 (surf DRATINI 33, SUPER ROD DRAGONAIR 48).
- The Dragon Shrine (Building + Pewter Gym, drawn like Sprout Tower): the first time in, the elder's five questions (Crystal's, as FireRed multichoice menus; a wrong answer is asked again). Then CLAIR comes in, is scolded and hands over the RISINGBADGE. On the next visit the elder gives a DRATINI at level 30 (Crystal's 15 plus 15); with every answer right its fourth move is EXTREMESPEED, as in Crystal. Check it with `tools/scenarios/dragon-shrine.txt` and the Den with `tools/scenarios/dragons-den.txt`.
- Emy's trade (the project owner's choice): she wants a DRATINI and gives DORIS the BAGON holding a SMOKE BALL.
- Hidden items now work in Johto's new maps: hidden-item flags are an 8-bit offset from `FLAG_HIDDEN_ITEMS_START`, so the free flags 0x4BD-0x4E7 serve with no code change (Route 44's ELIXIR, the Ice Path's MAX POTION, CARBOS and ICE HEAL, the Den's three).
- Route 44's trainers say Crystal's lines; its SUPER ROD is capped at 48.
- Debug start and playtest scenario `blackthorn` (`tools/reclamation.py build-playtest blackthorn`, or BLACKTHORN under Start → Cheats → Scenarios): as `icepath`, team four levels higher, HM07, at Blackthorn's Pokémon Center. Check the Gym with `tools/scenarios/blackthorn-gym.txt`.
- The Ice Path's B1F boulders now have their own flags (`FLAG_HIDE_ICE_PATH_B1F_BOULDER_1-4`): FireRed sets a fallen boulder's own flag, so without one a fallen boulder came back on re-entry.

**Closed or placeholder:**
- Left out of the Den (the project owner's choice 2026-12-07): Clair's scene on B1F (she gives TM02 at the Gym instead), the lake's buoys and whirlpool (open water), the elder's and Silver's Mt. Moon lines (Mt. Moon's rival battle isn't built).

## Route 44 and the Ice Path (built 2026-12-06)

**Built:**
- Route 44 (`tools/reclamation.py gen route44`, in `tools/gen/mahogany.py`): Crystal's terrain east of Mahogany (now connected), the Ice Path's mouth as General's rock mound with a cave door, Crystal's seven trainers at Crystal's +23 (46-50, the project owner's choice), VANCE and WILTON with VS Seeker rematches, three item balls (MAX REVIVE, ULTRA BALL, MAX REPEL), wild Pokémon at +23. As in Crystal, Blackthorn is reached only through the Ice Path.
- The Ice Path's five floors (`tools/reclamation.py gen ice_path`, `tools/gen/icepath.py`): Crystal's maps cell for cell, drawn like Union Cave with FireRed's Seafoam Islands tileset (its rock and ladders sit at the Cave tileset's numbers), Crystal's ICE as sliding ice (MB_ICE) and its PITs as holes. B1F's four STRENGTH boulders fall through the holes and appear on B2F, where they stop the player's slides (FireRed's Seafoam mechanism; B2F's boulders are hidden the first time the player enters 1F). B3F's ROCK SMASH rock. Items: HM07 WATERFALL, PP UP, PROTEIN, IRON, FULL HEAL, MAX POTION, TM44 (REST), NEVERMELTICE. Wild Pokémon at +24 (45-50). Each floor has one more cell of rock all round than Crystal's map (`PAD` in `icepath.py`, so every coordinate is Crystal's plus one): Crystal's floor often runs to the map's edge, and the rim of blue rock there, with the snowy rock top beyond, is how the Seafoam Islands look (the project owner's choice 2026-12-07). Pryce's Gym, whose ice also ran to both side edges, has one more column of rock on each side for the same rim (`GYM_PAD` in `mahogany.py`; its people, warps and statues are Crystal's x plus one). The lint reports floor at a cave map's edge with a rock-top border.
- Debug start `icepath` (`roms/pokefirered-debug-icepath.gba`): as `tintower`, at Mahogany's east edge, PILOSWINE with ROCK SMASH. Check it with `tools/scenarios/ice-path.txt`.

**Closed or placeholder:**
- Route 44's fruit tree is a bush (the project owner's choice).

## The Tin Tower and the end of the Suicune story (built 2026-12-06)

**Built:**
- Roaming RAIKOU and ENTEI (the project owner chose Crystal's way): from the Burned Tower on, each roams Johto's built routes on its own (Crystal's RoamMaps without the unbuilt Routes 44 and 45; Routes 40 and 41 are sea), level 50. On the route a beast is on, a quarter of the grass encounters are that beast; it flees on its first turn and keeps its HP and status; caught or knocked out it is gone. `src/roamer.c` (FireRed's one-roamer code made two; the second roamer lives in SaveBlock1's unused `dewfordTrends`, so the save layout is unchanged); the Burned Tower calls `special InitRoamer`. FireRed's own Kanto roamer is gone. Where each beast is is not saved (as in FireRed): after loading, each is on a random route.
- Suicune's sightings loop as in Crystal: Cianwood (with Eusine the first time) -> Route 42 -> Route 36 (new, by the sign north of the National Park gate) -> Cianwood again (no Eusine) -> ..., until the Tin Tower (VAR_MAP_SCENE_CIANWOOD_CITY 0/1/2, VAR_MAP_SCENE_ROUTE42 0/1/2).
- The Tin Tower's entrance: with the CLEAR BELL the right-hand sage has stepped aside (talking to them, the bell's chime). The Wise Trio's room: with the bell, GAKU, MASA and KOJI battle (NOCTOWL and FLAREON, JOLTEON or VAPOREON, all 48: Crystal's +16, as the Radio Tower); KOJI, beaten, steps aside (FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER). The room's east exits now take the player out (a new east-arrow tower mat, `TOWER_MAT_EAST`, in the Pewter Gym tileset), and the grass beside the house leads back in when the player presses left (`GRASS_WEST_EXIT`, appended by `gen lighthouse_tiles`; `tools/scenarios/wise-trio-way-back.txt`).
- Ecruteak's Tin Tower door opens onto Tin Tower 1F (Crystal's map, `gen ecruteak_interiors`; the walled middle is a dais). The first time: the player walks in, RAIKOU and ENTEI (each only while it still roams) look in and run, SUICUNE battles (level 50, the project owner's choice; legendary music). Run from, it stays at the dais's edge to be battled again; caught or beaten it is gone (FLAG_FOUGHT_SUICUNE) and its sightings end. Then EUSINE comes in, talks and leaves; three sages stay on later visits.
- Debug start `tintower` (`roms/pokefirered-debug-tintower.gba`): as `radiotower` with the Radio Tower cleared (CLEAR BELL, SILVER WING), outside the Tin Tower's entrance building. Check it with `tools/scenarios/tin-tower.txt` (the whole way in, the trio, the scene) and `tools/scenarios/suicune-sightings.txt` (the loop).
- The scenario command `win` takes `move N` (the Wise Trio's FLAREON takes EMBER with FLASH FIRE).

**Closed or placeholder:**
- Tin Tower 2F-9F, the roof and HO-OH are built (see The RAINBOW WING and HO-OH); the ladder on 1F is drawn once the player has the RAINBOW WING.
- The sages use FireRed's EXPERT class and portrait (no Sage in FireRed). Eusine's Tin Tower lines and the sages' lines on 1F are new text.
- The Pokédex's area page does not show the beasts in Johto (it shows Kanto only).

## The Masters League, part 1 (built 2026-12-17)

The plan for all four parts is docs/masters-league-plan.md.

- **GOLD's visit:** outside the player's house in PALLET TOWN once MOM has welcomed them (VAR_RECLAMATION_SCENE 7). VAR_MASTERS_LEAGUE 1.
- **The summit** in front of the INDIGO PLATEAU, from the stairs, by FLY (landing by the arches, not behind LANCE) or out of the POKéMON CENTER. It also plays if GOLD's visit was missed. VAR_MASTERS_LEAGUE 2.
- **Kanto's trainers** (`src/masters_league.c`): 262 trainers, 355 teams with their VS SEEKER ones, at levels 50 to 66 (`tools/reclamation.py gen masters_trainers`), fully evolved, IV 10, the moves of their level, prize money to match. Teammates are at most 3 levels below the strongest. A trainer whose team was already at level 60 or above keeps it. All count as unbeaten again. The first one met explains (VAR_MASTERS_LEAGUE 3).
- **BROCK:** the owner's team, IV 17, EV 85, two FULL RESTOREs, unlimited rematches, and on the first win the MT. MOON fossil the player did not take (the project owner, 2026-12-23, #109; it was TM37). CINNABAR's lab revives it as usual, after the first one if both are still in the bag. TM37 (SANDSTORM) is still at ROUTE 27's house and on VICTORY ROAD: `tools/tests/check_other_fossil.py`.
- **ROXANNE** (2026-12-18), the first of Hoenn's Leaders in Kanto's gyms: in BROCK's gym after the summit, nearest him, and BROCK waits until she is beaten. Rematches without limit. Her walking sprite is pokeemerald's, on the white palette, with walking frames made by `tools/gen/walk_frames.py` (Emerald's Leaders never walk). Check: `tools/tests/check_sprite_rules.py` (a sprite sheet without its conversion rule cut her head off).
- **Part 2, first batch** (2026-12-18): MISTY and LT. SURGE with the owner's teams; WALLACE and WATTSON before them, standing where DIANA and TUCKER did; MISTY with KYOGRE on ROUTE 20's islet and LT. SURGE with ZAPDOS in the POWER PLANT until each is beaten; GOLD, with his VICTORY ROAD team at level 67 to 72, at the door of the GYM whose Leader is the second to fall (`data/scripts/masters_league.inc`, VAR_MASTERS_RIVAL_PLACE), waiting there after a loss; LANCE names the Leaders still to beat, only those already built (`sMastersLeaders`). Checks: `tools/tests/check_masters.py`, scenarios `masters-misty`, `masters-surge`, `masters-gold`, `masters-water-electric`.
- **Part 2, second batch** (2026-12-19): ERIKA and KOGA with the owner's teams; BRENDAN follows the player into CELADON GYM and battles before they can go on, again after a loss, until he is beaten; GOLD can wait at both GYMs' doors. Checks: `tools/tests/check_masters.py`, scenarios `masters-brendan`, `masters-brendan-loss`, `masters-erika-koga`.
- **Part 2, third and last batch** (2026-12-19): SABRINA, BLAINE and GIOVANNI with the owner's teams; TATE and LIZA (a double battle) in SABRINA's room and FLANNERY in BLAINE's, beaten first; BLAINE with MOLTRES on MT. EMBER until he is beaten; GIOVANNI in VIRIDIAN GYM once the other seven Leaders are beaten, and he stays; MAY comes out of SAFFRON GYM as the player walks up to it and battles, again after a loss, until she is beaten; GOLD can wait outside SAFFRON's and CINNABAR's GYMs too; LANCE has lines for seven and for all eight beaten. Checks: `tools/tests/check_masters.py`, scenarios `masters-may`, `masters-may-loss`, `masters-sabrina-blaine-giovanni`.
- **MEW** (the project owner, 2026-12-23, #109): once BLAINE falls, he tells of something small and pink in his old mansion, and asks after it on later talks until MEW is caught. In the mansion's basement a last diary page (Sept. 2) lies on the lab's table, and MEW, level 70, is among the plants below it. Any ending but a catch (`FLAG_CAUGHT_MEW`) and it is back on the next visit; no LEAGUE win needed, unlike LUGIA, HO-OH and CELEBI. The words, the level and the spot are the agent's. `tools/tests/check_mew.py`, `tools/scenarios/mew.txt`.
- **Text colours** (2026-12-18): every person added after WHITNEY spoke in grey (no entry in `sTextColorTable`); they have theirs now. Check: `tools/tests/check_text_colors.py`.
- **The League, part 3** (2026-12-19): KANTO's side of the door opens once all eight Leaders are beaten; until then it leads to the JOHTO LEAGUE, and the attendant says why. LORELEI, BRUNO, AGATHA and LANCE (his RAYQUAZA is shiny) with the owner's teams, then GOLD as Champion with his second team, HO-OH last; nothing he or anybody says before the battle gives it away. LANCE leads the player to the Hall of Fame (VAR_MASTERS_LEAGUE 4); no credits, back in the Plateau's POKéMON CENTER; it can be played again. LORELEI in the SEAFOAM ISLANDS, AGATHA by CERULEAN CAVE and LANCE in the DRAGON'S DEN until each is beaten. Checks: `tools/tests/check_masters_elite_four.py`, scenarios `masters-elite-four`, `masters-elite-four-loss`, `masters-scenes`; start MASTERS ELITE4 (`build-playtest masterselite`).

Placeholders: LANCE's word about {RIVAL} leads nowhere until part 4 (MT. SILVER). MIGUEL in MT. MOON does not battle again if his fossil was taken (his battle is part of that scene). The scenes' words are the agent's.

Checks: `tools/tests/check_masters.py`, `tools/scenarios/masters-summit.txt`, `masters-after-summit.txt`, `masters-fly.txt`, `masters-roxanne.txt`; scenario MASTERS.
- **MT. SILVER and the end, part 4** (2026-12-20; `tools/gen/mtsilver.py`, choices in docs/masters-league-plan.md): ROUTE 28 and its house, the mountain's foot with its POKéMON CENTER, Rooms 1 to 3 and the item rooms, Crystal's maps cell for cell; wild POKéMON 60 to 70 (Gold, Silver and Crystal's species). `VAR_MAP_SCENE_MT_SILVER` counts BRENDAN, MAY, SILVER, BLUE (1 to 4). `VAR_MASTERS_LEAGUE` 5: BLUE beaten, on the way to the Hall of Fame; 6: POKéMON MASTER. Room 1 is dark (FLASH), as in Crystal; its stairs up are reached on foot, the items beyond water need SURF and WATERFALL. Check: `tools/tests/check_mt_silver.py` (the MT. SILVER scenario, `build-playtest mtsilver`); scenarios `tools/scenarios/mt-silver-*.txt`.
- **BLUE's music (the project owner, 2026-12-21 and 2026-12-22).** The mountain's music fades out as he first speaks and nothing plays until the battle, which plays Red and Blue's last-battle theme on Game Boy voices (`MUS_VS_BLUE_LAST`): that sound is for this battle only, and his Indigo Plateau Champion battle keeps FireRed's arrangement. After the first win nothing plays either, up to the Hall of Fame (`savebgm MUS_NONE` before the battle; the next map clears it). Later battles with him return to the mountain's music.

## The RAINBOW WING and HO-OH (built 2026-12-16)

The project owner's idea: after the Reclamation PROF. OAK gives the RAINBOW WING, so the player goes back to Johto for HO-OH. The details marked * are the agent's choices, for the project owner to review.

- After the credits (VAR_RECLAMATION_SCENE 6 or more) OAK, in his LAB, gives the RAINBOW WING (item 284, was RM. 6 KEY; its icon is drawn for it)*. It came from an old man in PEWTER, as in Pokémon Gold*. MOM's scene at home sends the player to him*. Later he reminds the player, gives the hint about a League win, or admires HO-OH, then rates the POKéDEX.
- Not needed: the three beasts (Crystal asks for all three)*. A player who has caught them hears a special line from the sage at (5,9) on 1F.
- FLAG_RECEIVED_RAINBOW_WING opens the tower, not the item, so a full KEY ITEMS pocket locks nobody out.
- 2F-9F and the roof (`tools/reclamation.py gen tin_tower`, `tools/gen/tintower.py`): Crystal's floors cell for cell, with its one-way gaps (hopped over), warp panels, eleven item balls and three hidden items. 5F and 7F have one more wall row on top. The roof has four more rows at the bottom, so its edge is never on screen.
- Wild Pokémon: RATICATE 52-56 and HAUNTER 52-54 (Crystal's RATTATA and GASTLY, evolved, at +32)*.
- HO-OH on the roof: level 70 with the SACRED ASH*, after FireRed's own Navel Rock scene. Caught: gone for good. Run from: back on the next climb. Knocked out: gone until the next win at either LEAGUE*. It shares FireRed's flags with Navel Rock's HO-OH, so only one can exist (Navel Rock cannot be reached in this game).
- (Done 2026-12-22.) The SILVER WING has its own icon: the RAINBOW WING's feather in silver (`gen silver_wing_icon`).
- Playtest scenarios `rainbowwing` (in front of OAK) and `hooh` (the tower's door, with the WING). Checks: `tools/scenarios/rainbow-wing.txt`, `tools/scenarios/ho-oh.txt` (the whole climb), `tools/tests/check_tin_tower.py` (every item and the roof reachable, always a way back; `--route` prints the climb), `tools/tests/check_ho_oh.py` (the three endings).

## The Whirl Islands (built 2026-12-06)

**Built:**
- Crystal's eight maps cell for cell (`tools/reclamation.py gen whirl_islands`, `tools/gen/whirlislands.py`, drawn like Union Cave): the four island caves (NW, NE, SW, SE), the inner cave, B1F, B2F and Lugia's chamber, with Crystal's warps between them and Route 41's four cave doors (`gen route41` draws the mounds).
- New for these maps (in `tools/gen/unioncave.py`'s `cave_floor`): ledges that hop south and west, an opening in a wall's face (B1F to the inner cave, B2F to the chamber) and B2F's waterfall, which carries a surfer down by itself and cannot be climbed, as in Crystal.
- Crystal's ten item balls (ULTRA BALL x2, FULL RESTORE x2, CARBOS, CALCIUM, NUGGET, ESCAPE ROPE, MAX REVIVE, MAX ELIXIR) and B1F's STRENGTH boulder.
- Wild Pokémon: Crystal's tables (KRABBY, ZUBAT, SEEL, GOLBAT; HORSEA, TENTACRUEL, SEADRA on the water; Crystal's fishing group) at +20, so 42-47 (ADR 0004; the player comes here after Pryce).
- Town Map: WHIRL ISLANDS (MAPSEC_WHIRL_ISLANDS); the four island caves show the name on entering.
- Sabrina (the project owner's scene, 2026-12-06): the first time the player reaches the landing in front of Lugia's chamber on B2F, she walks out of it, says she is surprised to see the player so far from Kanto, that since the player beat her she has travelled to strengthen her psychic powers and was drawn here, notices the player's Pokémon are not the ones she remembers, and teleports away (fade to black). VAR_MAP_SCENE_WHIRL_ISLANDS_B2F 1 afterwards. Plot point for later: Lugia is her ace in the Kanto Gym Leader rematches (not built).
- Lugia waits in its pool (level 50, the project owner's choice) for a player carrying the SILVER WING, as in Crystal; the Radio Tower's DIRECTOR gives the Wing, as in Pokémon Silver (the project owner, 2026-12-06). Without it the pool is empty; caught or beaten it is gone (FLAG_HIDE_WHIRL_ISLANDS_LUGIA), run from it stays. Catching it does not stop Sabrina's later Lugia (the project owner's choice: two Lugias can exist).
- Check the scene with `tools/scenarios/whirl-islands-sabrina.txt`.
- Check it with `tools/scenarios/whirl-islands.txt`. Debug start `whirlislands` (`roms/pokefirered-debug-whirlislands.gba`): the Radio Tower start's story state, outside Cianwood's Pokémon Center, POLIWRATH with SURF, WHIRLPOOL and STRENGTH.

**Closed or placeholder:**
- The caves are lit. Crystal's are dark and need FLASH, and Johto has no FLASH to give yet (Crystal's comes from Sprout Tower).
- B1F's three hidden items (RARE CANDY, ULTRA BALL, FULL RESTORE) are in since 2026-12-22 (see "Hidden items" under "Still open, everywhere").
- Crystal's ladders look the same going up or down; here each is a hole or a ladder. Two pairs join rooms on one level in Crystal (NW and SW; NW and the inner cave), so one end of each is drawn as a way down and the other as a way up.
- The surf from Cianwood through a whirlpool to an island's door in one run: `tools/scenarios/cianwood-to-whirl-islands.txt` (checked 2026-12-22). Not checked in the emulator: fishing, and the wild tables in play.

## FLY in Johto (built 2026-12-06)

- Each Johto town is a FLY destination once the player has entered it (the town or any map in it, such as a house or the Underground), as Kanto's towns are. FLY lands just below the town's POKéMON CENTER door; in New Bark, below ELM's LAB (the HEAL_LOCATION_* spots in `src/data/heal_locations.json`). The Route 32 POKéMON CENTER is not a destination, as in Crystal.
- How: nine flags `FLAG_WORLD_MAP_NEW_BARK_TOWN` … `FLAG_WORLD_MAP_MAHOGANY_TOWN` (system flags 0x8C3-0x8CB). Kanto sets its flags from each town's script (`setworldmapflag`); Johto's are set in C on every map load from the map's MAPSEC (`SetJohtoTownVisited`, `src/overworld.c`; the town table is `sJohtoTownFlags` in `src/region_map.c`), so no town script or generator changes. A save from before this change marks a town the next time the player enters it.
- FLY still needs the STORMBADGE and HM02 (Chuck's wife). In Johto the FLY map shows only Johto, and in Kanto only Kanto: no flying between the regions. Kanto's FLY is FireRed's, unchanged.
- The debug starts mark the towns their story has passed, and from `olivinegym` on, PIDGEOT knows FLY.
- Check it with `tools/scenarios/fly.txt` (debug start `radiotower`): the map with nine towns, a flight to Mahogany, and an unvisited town that can't be chosen.

## The Radio Tower takeover: Goldenrod Underground and Radio Tower 1F-5F (built 2026-12-06)

**Scope chosen by the project owner:**
- The Radio Tower arc only: the broadcast, Goldenrod's Underground (the tunnel, its switch rooms, the warehouse and the DIRECTOR) and the Radio Tower 1F-5F. Route 44 onward is the next round.
- The trigger: leaving Pryce's Gym with the GLACIERBADGE (VAR_MAP_SCENE_MAHOGANY_TOWN 1), every radio in Mahogany plays the Rockets' broadcast (FLAG_RADIO_TOWER_TAKEOVER); then a man stands on Mahogany's east road (19,9) until the tower is cleared. During the takeover a Rocket stands beside the Radio Tower door and each Underground hut in Goldenrod, and the tower plays the Rocket hideout theme (`GetLocationMusic`).
- Who is about follows Crystal's events, worked out on each map load from FLAG_RADIO_TOWER_TAKEOVER and FLAG_CLEARED_RADIO_TOWER into temporary flags (`RadioTower_EventScript_HidePeople`, RadioTower_1F): Rockets only during the takeover; the tower's visitors away during it; some people only after it; the 2F BLACK BELT who keeps visitors off the stairs only before it.
- Goldenrod's three "closed" doors are open: the Radio Tower (5,15) and the Underground huts (10,7), (9,30), which are FireRed's Underground Path entrances (`GoldenrodCity_UndergroundNorthEntrance`, `...SouthEntrance`).
- The tunnel (`tools/reclamation.py gen goldenrod_underground`): FireRed's Underground Path look, 8 wide and Crystal's 36 long, with Crystal's side passage through the east wall near the north end (rows 9-11) to the basement door (13,8). Four trainers (two POKéMANIACs, two SUPER NERDs; 37-40 at first, Crystal's +8 since 2026-12-14: see the notes above), the bitter-herb GRANNY (ENERGYPOWDER, ENERGY ROOT, HEAL POWDER, REVIVAL HERB), a NUGGET (Crystal's COIN CASE). The door is shut until the BASEMENT KEY opens it (FLAG_USED_BASEMENT_KEY): then it is a dark doorway to walk up into. The door and the wall joins of the passage are five metatiles appended to FireRed's UndergroundPath tileset (existing tiles only).
- The switch rooms and the warehouse (`gen goldenrod_switch_rooms`, `gen goldenrod_warehouse`): Crystal's terrain cell for cell in the hideout's look. The eleven shutters and three switches plus the emergency switch follow Crystal's table: which shutters are open depends on the order the switches are flipped (specials `UndergroundFlipSwitch`, `UndergroundSwitchIsOn`, `UndergroundDrawDoors` in `src/field_specials.c`; VAR_UNDERGROUND_SWITCHES, VAR_UNDERGROUND_DOORS). Silver comes down the stairs behind the player and battles (VAR_MAP_SCENE_GOLDENROD_UNDERGROUND_SWITCH_ROOMS). The DIRECTOR in the warehouse gives the KEYCARD (FLAG_RESCUED_RADIO_DIRECTOR). Items: SMOKE BALL, FULL HEAL, MAX ETHER, TM35 (Crystal's TM35 by number: FLAMETHROWER in Gen 3), ULTRA BALL.
- The Radio Tower (`gen radio_tower_1f` .. `5f`): Crystal's floor plans (the rooms, where the staircases and studios are) laid out the way FireRed lays out its own office building, Celadon's Condominiums (Building + Condominiums), not Crystal's cells: 18x10, the top wall two cells high, a staircase's landing on the first floor row (x, 2) with its picture in rows 1-3, inner walls two cells thick, bookshelves and pictures in the wall faces, desks three cells wide. Crystal's cell-for-cell plan cut that furniture in pieces (the project owner's playtest, 2026-12-06). Mirrored staircases, the 1F reception counter (the player talks to the receptionist across it), 1F's rug and 3F's open doorway are metatiles appended to the tileset (`gen radio_tower_tiles`, existing tiles only). 1F also has HeartGold's rug, staff stools and a visitors' table with two armchairs. Every staircase leans on a side wall or on the staircase next to it (the generator stops otherwise). 3F's east stairs are in a room of their own behind a wall; the KEYCARD reader (14,6) opens an archway in it at (16,5)-(16,6) (FLAG_USED_KEYCARD), which the player walks under (the project owner's choice over a warping door): an appended metatile draws the wall's upper face over the player. 4F's east staircases stand side by side with their landings together, as FireRed's do. The COOLTRAINER on 3F gives TM11 SUNNY DAY after the tower is cleared. `tools/scenarios/radiotower_tour.txt` photographs every floor.
- The warehouse's back door comes out in front of the Department Store's lift on 1F, at (6,2), an arrival-only warp (Crystal: the store's basement, which is not built).
- 5F: the false DIRECTOR is the hideout's male executive (the anime's James team, WEEZING 45, VICTREEBEL 44, GYARADOS 46): he walks up as the player comes off the west stairs (0,3), battles, and gives the BASEMENT KEY (VAR_MAP_SCENE_RADIO_TOWER_5F 1). Jessie (ARBOK 45, WOBBUFFET 45, LICKITUNG 47) guards the east side. The boss is a new executive in Crystal's Archer role: GOLBAT 45, MUK 45, MIGHTYENA 46, NIDOKING 46, HOUNDOOM 48 (SITRUS BERRY; two HYPER POTIONs). Executive Max runs the broadcast from the studio, watches his executive lose, says his piece and leaves with the Rockets without a battle, still holding the Stolen Party (the project owner: Max fighting with a weaker team than the one he stole would make no sense). The DIRECTOR then comes up the east stairs and gives the CLEAR BELL (item 282; a key item that does nothing yet, kept for the Tin Tower) and the SILVER WING (item 283, for Lugia in the Whirl Islands, as in Pokémon Silver) (FLAG_CLEARED_RADIO_TOWER).
- 4F: a new executive (RATICATE 43, HYPNO 44, GOLBAT 45) below the east stairs, in Crystal's Executivem2's place.
- Levels: ordinary trainers at Crystal's +16 (37-43; the project owner: building experience towards the Reclamation), the executives 44-48, Silver SNEASEL 44, GOLBAT 45, MAGNETON 45, HAUNTER 45, KADABRA 45 and his final-form starter, the one weak to the player's, at 47. No VS Seeker rematches.
- Every battle with Silver or Gold now whites out on a loss like any trainer's (lose money, back to the last Pokémon Center): Cherrygrove, Azalea, Violet, the Burned Tower, Olivine and the Underground (the project owner, 2026-12-06). Two stay free losses: Max at the Slowpoke Well, and Silver's first battle in Elm's lab, which runs inside the starter-choosing script and would strand the story if it whited out.
- New items in FireRed's unused slots: KEYCARD (281, was RM. 1 KEY; FireRed's own CARD KEY stays Silph Co.'s), CLEAR BELL (282, was RM. 2 KEY, with the SOOTHE BELL's icon); SILVER WING (283, was RM. 4 KEY, with the SHARP BEAK's icon as a stand-in: FireRed has no wing icon); the BASEMENT KEY (271) has a new description.
- Check it with `tools/scenarios/radiotower.txt` (the whole arc, battles won with the 1-HIT KO cheat and the new `win` scenario command). Debug start `radiotower` (`roms/pokefirered-debug-radiotower.gba`): the hideout cleared, Pryce beaten, the broadcast heard; outside the Radio Tower, team at 46-49.

**Closed or placeholder:**
- The warehouse's way out (17,2) leads up into the Department Store's 1F entrance (one way): Crystal's Department Store B1F is not built.
- Route 44: the man on Mahogany's east road leaves once the tower is cleared; the road leads on to Route 44 (see Route 44 and the Ice Path).
- Left out for now (no Pokégear, BLUE CARD or LUCKY NUMBER show): the radio quiz, the Lucky Number man, BUENA and her prize desk, DJ MARY's PINK BOW (not in Gen 3), the bargain merchant and the haircut brothers. Crystal's hidden items in the Underground are in since 2026-12-22.
- Burglars use FireRed's MAN overworld sprite, Super Nerds the BOY sprite; the executives use the grunt sprites, Max his own (ADR 0010), the false DIRECTOR the GENTLEMAN.

## Mahogany's souvenir shop, Team Rocket's hideout, HM09 and Pryce's Gym (built 2026-12-05)

**Scope chosen by the project owner:**
- From Lance waiting in the souvenir shop to Pryce's GLACIERBADGE; stopping before the Radio Tower.
- The shop (Crystal's MAHOGANY_MART_1F): once the player has agreed to help at the Lake, Lance and his DRAGONITE wait inside; DRAGONITE's HYPER BEAM knocks the BLACK BELT aside, Lance finds the stairs behind the fridge and goes down first (VAR_MAP_SCENE_MAHOGANY_MART). FireRed's Mart has no stairs: `tools/reclamation.py gen mahogany_mart_tiles` appends the hideout's stairwell metatiles to the Mart tileset, and the shop draws them over its fridge (x7-9, y0-2) with setmetatile. Walk up onto (7,1) and right to go down. Once the hideout is cleared its Rocket staff are gone and a GRANNY sells Crystal's later list without RAGECANDYBAR and FLOWER MAIL.
- The hideout, B1F-B3F (`tools/reclamation.py gen rocket_base_b1f`, `b2f`, `b3f`; `tools/gen/hideout.py`): Crystal's terrain cell for cell in FireRed's hideout look (Building + SilphCo): thick walls as wall faces, one-cell walls as teal partitions, furniture (crates, computers, lockers for bookshelves, plants, tables, desks), the transmitter as two Silph generators over computers. Every Crystal stair, ladder and warp panel is a SilphCo teleport pad (FireRed draws stairs only as 3x3 stairwells); the locked doors are orange shutters.
- B1F: the security cameras are FireRed's PERSIAN statues ("A security camera, made to look like a PERSIAN…"); walking past one calls two grunts in turn (Crystal's positions and paths), until the switch in the computer by the lockers (19,11) turns them off. 22 hidden floor traps start a wild VOLTORB 38, GEODUDE 36 or KOFFING 36 (a white flash and a cry), each once.
- B2F: Lance heals the team; the transmitter room door opens with MURKROW's password; Executive F (with a grunt) battles, DRAGONITE and Lance join; then the player knocks out or catches the three ELECTRODE (38) powering the transmitter while Lance takes the other side. Lance then gives HM09 WHIRLPOOL; the hideout is cleared (the toll gate's Rockets leave, the Fisher leaves the Gym door, the Lake's trainers and people come back, Route 43's gate gets an officer who gives TM36 SLUDGE BOMB).
- B3F: Lance tells of the two passwords as the player comes down beside him (or when talked to, if the player came another way); the grunts who know them (Grunt F5: SLOWPOKETAIL, Grunt M28: RATICATE TAIL) tell them after battle; Silver walks in, talks and shoves the player aside (no battle: the project owner's choice); Executive M waits behind the door; MURKROW (FireRed's SPEAROW sprite) repeats "HAIL GIOVANNI".
- Levels (Crystal +15; ADR 0004): grunts 31-34, scientists 35-39; the two executives 40-42 (Crystal +15 would be 37-40; the project owner asked for 40 or higher) with the anime's teams: Executive M as James (WEEZING, VICTREEBEL, GYARADOS), Executive F as Jessie (ARBOK, WOBBUFFET, LICKITUNG); no VS Seeker rematches. Items: HYPER POTION, NUGGET, GUARD SPEC., TM46 THIEF, PROTEIN, X SPECIAL, FULL HEAL, ICE HEAL, ULTRA BALL.
- HM09 WHIRLPOOL (ADR 0008): item 347 (FireRed's empty ITEM_15B), learnable by every Water-type (a rule in `CanMonLearnTMHM`, no learnset bits), not forgettable like the other HMs. Field use needs the GLACIERBADGE: press A facing a whirlpool while surfing, or choose it in the party menu. The whirlpool metatile (0x318, Viridian City tileset) has the new behaviour MB_WHIRLPOOL (0x14); a calmed whirlpool is open sea until the map reloads, as in Crystal. Route 41's four whirlpools can now be crossed. Check it with `tools/scenarios/whirlpool.txt` (debug start `route40`).
- Pryce's Gym (`tools/reclamation.py gen mahogany_gym`): Crystal's sliding-ice floor cell for cell, in Icefall Cave's look (General + SeafoamIslands, FireRed's only sliding ice). Five trainers at Crystal +13 (37-41), no rematches. Pryce (the project owner's team): DEWGONG 42, CLOYSTER 43, SNEASEL 43, DELIBIRD 42, PILOSWINE 45 (SITRUS BERRY); HYPER POTION and FULL RESTORE. Prize: GLACIERBADGE and TM13 ICE BEAM (Crystal: TM16 ICY WIND).
- Every Johto Gym Leader now has two healing items (the project owner's request).
- After the first play test (the project owner's requests): LANCE walks (`tools/reclamation.py gen lance_sprite` adds six walking frames to FireRed's three-frame sheet; before, he glided); DRAGONITE is redrawn (`gen dragonite_sprite`; its old sheet had no tile-order rule in `spritesheet_rules.mk` and came out scrambled, as did RED GYARADOS's); beaten Rockets run off instead of vanishing (the camera grunts back the way they came, Executive F and her grunt off to the right); a spent camera or trap no longer freezes the player (a step trigger that only `end`s leaves the player stuck mid-step; it now `releaseall`s).
- After the second play test (the project owner's notes): DRAGONITE stays one 16x16 tile (a 32x32 try was too big); the shop plays the Rocket hideout theme until the hideout is cleared and Cherrygrove's after, as Crystal does (a special case in `GetLocationMusic`); the hideout's desks are Silph Co's one-row grey tables (its white desks need four rows and looked cut off; its big grey meeting table read as a blank rectangle and is two tables instead); the ELECTRODE have their own sprite (`gen electrode_sprite`, VOLTORB's colours swapped) and PRYCE his (`gen pryce_sprite`: first FireRed's OLD_MAN_2 in a grey coat and red scarf; since 2026-12-07, the project owner's pick of three, OLD_MAN_2 with a full head of white hair and an ice-blue coat in the npc_pink palette; the three options are kept out of Git in `.reclamation/sprite-options/`). A trainer who spots the player mid-slide on the Gym's ice now stands them up (`PlayerStopForcedMovement`): the slide's frozen stride looked like running; Executive M no longer counts three years since Team Rocket disbanded; Lance's farewell speaks to the stolen team; Pryce gives "TM13" and then says what it is; the Gym has one more row below the floor, the cave's wall with Icefall Cave's patch of daylight under the exit.
- Check it with `tools/scenarios/hideout.txt` (the scenes between battles). Debug start `mahogany` (`roms/pokefirered-debug-mahogany.gba`): the Lake done (RED SCALE, Lance asked for help), outside the souvenir shop, team at 43-46.

**Closed or placeholder:**
- Skiers and Boarders are COOLTRAINER classes and pictures, with the BEAUTY and ROCKER overworld sprites (FireRed has no Skier or Boarder).
- The ELECTRODE use the VOLTORB overworld sprite; MURKROW uses SPEAROW's; the executives use the grunt sprites.
- Crystal's hidden REVIVE (B1F) and FULL HEAL (B2F) are in since 2026-12-22.
- No rematches with the Gym trainers (as in Morty's and Chuck's Gyms).

## Route 42, Mahogany Town, Route 43 and the Lake of Rage (built 2026-12-05)

**Scope chosen by the project owner:**
- Route 42 with its Ecruteak gate, Mahogany Town, Route 43 with its two gates and Team Rocket's toll, the Lake of Rage up to the RED GYARADOS and Lance; stopping where Lance flies off to meet the player in Mahogany. Ecruteak's east road is open (its "closed" sign is gone).
- Maps from Crystal's terrain, cell for cell (`tools/reclamation.py gen route42`, `mahogany`, `route43`, `lake_of_rage`; `tools/gen/mahogany.py`). Route 42's Ecruteak gate is Route 8's east-west gate at its west end; Route 43's two gates (Mahogany's at its south end, the toll gate in the middle) are Route 5's north-south gate. Mahogany's buildings are Viridian's (green house cut to 4 wide, Gym, Pokémon Center), as Olivine's. FireRed draws ledges at least two wide, so Crystal's single ledge cells are bushes. FireRed draws water's south shore on the grass below it; where Crystal's water ends on trees or bushes, its bottom row is grass (`shore_lips` in `tools/gen/common.py`; also applied to Olivine, Cianwood and Route 41, 2026-12-05, after the project owner saw shoreless ponds).
- Trainers at Crystal's +15 (38-42), all with VS Seeker rematches (`.reclamation/mahogany_trainers.py`); wild Pokémon +20, with Crystal's water and fishing tables. The Lake's four trainers (Andre, Raymond, Aaron, Lois) are hidden until the Rocket Hideout is cleared, as in Crystal.
- Team Rocket's toll: every time the player enters the toll gate, the two Rockets take ¥1000, or all the player has if less (Crystal's ROUTE43GATE_TOLL). They leave with the Hideout.
- Suicune waits on Route 42 behind the Cut tree once it has run from Cianwood; stepping on (24,14) it bounds away (VAR_MAP_SCENE_ROUTE42).
- The RED GYARADOS (the project owner's choice): shiny (`special MakeScriptedWildMonShiny`), level 42, catchable, with its own overworld sprite (`tools/reclamation.py gen red_gyarados_sprite`). After the battle (won, caught or run from) it is gone and the RED SCALE is left (item 270, Ruby and Sapphire's SOOT SACK slot); Lance appears on the shore; he knows the player (the Kanto Champion, whose team Team Rocket took), asks for help and leaves by Fly, as the player does (`special NpcFlyAway`: DRAGONITE's picture, then FireRed's Fly bird swoops down and carries him off) (FLAG_DECIDED_TO_HELP_LANCE). A loss leaves it there for another try.
- Mahogany: Pokémon Center (heal spot), the souvenir shop's Mart (Crystal's list without SLOWPOKETAIL), the RED GYARADOS speech house. Lake of Rage: the Hidden Power house (TM10), the fishing guru's house (his story only), Wesley (BLACK BELT; every day, as there is no clock), ELIXIR, TM17 PROTECT (Crystal's TM DETECT), hidden FULL RESTORE and RARE CANDY. Route 43's fruit tree is a PERSIM BERRY ball (Crystal's BITTER BERRY).
- Check it with `tools/scenarios/mahogany.txt`. Debug start `route42` (`roms/pokefirered-debug-route42.gba`): Jasmine beaten, HM01, at Ecruteak's east edge, team at 41-44 (TYPHLOSION cuts, POLIWRATH surfs), ¥5000.

**Closed or placeholder:**
- Mt. Mortar's three mouths are open (the middle one since 2026-12-22; next sections).
- Mahogany's Gym is blocked by the Fisher until the Hideout is cleared, as in Crystal (built in the next round, above).
- The RAGECANDYBAR man has no candy ("the new batch isn't ready"): FireRed has no RAGECANDYBAR item. The fishing guru doesn't measure MAGIKARP yet.
- Music: Mahogany uses Cherrygrove's theme, the routes and the Lake Route 36's (Crystal's Mahogany and Lake of Rage themes are not converted).
- Route 42's and the Lake's hidden MAX POTIONs, left out when FireRed's hidden-item flags seemed used up, are in since 2026-12-22.
- Route 42's Apricorn trees are left out (FireRed has no Apricorns).
- Lance uses FireRed's Lance sprite, with walking frames added (see the hideout).
- The RED SCALE does nothing (Mr. Pokémon trades it for the EXP. SHARE in Crystal; here PROF. ELM's aide gives that in AZALEA).

## Mt. Mortar, part 1: the KARATE KING's followers (built 2026-12-14)

**Side story (the project owner's idea, for issue #69; plan and part 2: `docs/mt-mortar-plan.md`):** KIYO trains inside Mt. Mortar and his followers train around him. The teams, places and lines are the agent's.
- 1F outside and 1F inside, Crystal's cell for cell (`tools/reclamation.py gen mt_mortar`, `tools/gen/mtmortar.py`), with Route 42's left and right mouths. They are joined on foot, so Mahogany can be reached without SURF, as in Crystal.
- HANK stands at Crystal's STRENGTH boulder. Once GORO, DAIKI and MIKA are beaten he battles, then pushes the boulder aside for good (HM04 is only in Olivine). Crystal's MILLER and MARKUS keep their places and lines. Teams 29-30 in front, 32-35 in the hall.
- KIYO (HITMONLEE 36, HITMONCHAN 36, MACHAMP 38) stands in the hall, not in B1F behind the waterfall as in Crystal, and gives TYROGUE at level 25 (Crystal: 10).
- Everyone but HANK and KIYO is a VS Seeker rematch; the VS Seeker now works in every cave, not only in towns and on routes.
- Crystal's six item balls there and the hidden HYPER POTION; wild POKéMON at Crystal's +14 (27-30), fishing capped at 33 outside.
- `tools/reclamation.py lint` now also reports a trainer standing on, or walking onto, the only cell to a dead end with someone or something in it: RENA first stood on the one cell to the whole hall.
- Debug start `mtmortar` (picker: MT.MORTAR): MORTY beaten, outside the left mouth. Checks: `tools/scenarios/mt-mortar.txt`, `mt-mortar-followers.txt`, `cave-vs-seeker.txt`.

**Placeholder:** FireRed has no SUPER NERD sprite, so MARKUS uses the SCIENTIST's, as FireRed's own SUPER NERDs do. The music is Union Cave's.

## Mt. Mortar, part 2: the lake, the waterfall, 2F and B1F (built 2026-12-22)

The rest of Crystal's mountain, as `docs/mt-mortar-plan.md` planned it. The choices marked "the agent's" are for the project owner's review.
- Two new maps, `MtMortar_2F` and `MtMortar_B1F`, Crystal's cell for cell (`tools/reclamation.py gen mt_mortar` now draws all four), and ROUTE 42's middle mouth open (`gen route42`). Nine new warps, each paired as in Crystal: the middle mouth, the door above the waterfall to 2F, the island's ladder to B1F, and 1F inside's two ladders.
- What needs what, as in Crystal: the middle mouth is reached by SURF along ROUTE 42; from it the island's ladder to B1F is on foot, most of B1F and the lower lake need SURF, B1F's boulder needs STRENGTH, and only the door to 2F needs WATERFALL (CLAIR's badge). So B1F opens once the player can SURF, and 2F after CLAIR.
- Wild POKéMON: B1F at Crystal's +14 like 1F (29-32), 2F at +18 (46-50) (the agent's); fishing capped at 35 and 53.
- Crystal's item balls: 1F inside's last three (MAX REVIVE, MAX POTION, IRON), 2F's six and B1F's five, and both hidden items. 2F's TM40 DEFENSE CURL is not a TM in Gen 3: TM19 GIGA DRAIN, found nowhere else in JOHTO, lies there (the agent's).
- HUGH, MARKUS's lost partner, on 2F: SEADRA 53 with Crystal's moves (Crystal: 39; +14 like MARKUS, the agent's), a VS Seeker rematch, Crystal's lines (he asks after a SLOWPOKE, which MARKUS has). He is drawn as MARKUS is.
- KIYO stays in the hall on 1F (part 1), so B1F has no one in it.
- Checks: `tools/tests/check_mt_mortar_part2.py` (25: every new warp lands on its partner, every new item ball, HUGH's battle); `tools/scenarios/mt-mortar-part2.txt` walks in by the middle mouth, SURFs the lake, climbs the waterfall and enters 2F. The boulder was pushed with STRENGTH in the emulator. Lint: 0 problems in 257 maps.
- No new picker scenario: the ROUTE 27 scenario has SURF, WATERFALL and STRENGTH; FLY to MAHOGANY TOWN and SURF west along ROUTE 42.

**Not checked in play:** the walk through 2F and B1F on foot and by SURF (the generator checks every item and person stands on ground the player can reach), the wild tables in play, HUGH's rematch.

## Routes 40 and 41, Cianwood City and Chuck's Gym (built 2026-12-05)

**Scope chosen by the project owner:**
- Route 40 (the beach and sea west of Olivine), Route 41 (open sea), Cianwood City and its buildings, Chuck's Gym; then back to Olivine: the pharmacist's SECRETPOTION heals AMPHY, and Jasmine goes back to her Gym and battles.
- Maps from Crystal's terrain (`tools/reclamation.py gen route40`, `route41`, `cianwood`, `cianwood_gym`; `tools/gen/cianwood.py`). Crystal's buoys are one-cell rocks; its whirlpools are a new WHIRLPOOL metatile (solid; appended by `gen lighthouse_tiles`); its cliffs (UP_WALL) are solid, so the mountains behind them are trees.
- Each gap in the Whirl Islands' rock fences holds a whirlpool, which HM09 WHIRLPOOL calms (docs/adr/0008). Each island's rocky mound is drawn as FireRed draws the Seafoam Islands on Route 20, with a cave door into the Whirl Islands (below).
- Swimmers at Crystal's +14, all with VS Seeker rematches; Chuck's Black Belts at +12 (no rematches, as Morty's Gym). Wild sea Pokémon +14, with Crystal's fishing groups. Route 41's Denise is `TRAINER_SWIMMER_FEMALE_DENISE_JOHTO` (FireRed has a Denise already).
- Chuck (the project owner's team): PRIMEAPE 37, HITMONTOP 38, MACHOKE 38, POLIWRATH 40 (SITRUS BERRY); PRIMEAPE and MACHOKE know FOCUS PUNCH. He throws his boulder aside before the battle, as in Crystal. Prize: STORMBADGE and TM01 FOCUS PUNCH (Crystal: DYNAMICPUNCH). Three Strength boulders bar the way to him.
- Suicune watches from north of the town; stepping on (11,16) it bounds past and away over the sea, then Eusine walks up, talks, battles (Crystal's team at +14: DROWZEE 37, HAUNTER 37, ELECTRODE 39; TRAINER_EUSINE_CIANWOOD, the project owner's choice on 2026-12-06, which reverses the earlier no-battle choice) and leaves. Check it with `tools/scenarios/eusine-cianwood.txt`.
- Cianwood: Pokémon Center (heal spot), the Pharmacy (SECRETPOTION once Jasmine has explained, then a medicine mart), Mania's SHUCKLE (level 25, ORAN BERRY), the Poké Seer (says where and at what level a Pokémon was met: `special PokeSeer_ReadMon`), the Lugia speech house, Chuck's wife (HM02 FLY after the badge). Monica of Monday stands on Route 40 every day; she battles, then gives the SHARP BEAK.
- Jasmine (the project owner's team): MAGNETON 39, SKARMORY 39, OMASTAR 40, SCIZOR 41, STEELIX 42 (SITRUS BERRY); OMASTAR for her Rock-type past (Crystal's Lighthouse 3F: she "used to use rock POKéMON like ONIX"). Prize: MINERALBADGE and TM23 IRON TAIL, as in Crystal. Her Gym has no other trainers, as in Crystal. FireRed's AI sends in whichever POKéMON matches up best, so STEELIX isn't always last.
- Route 40's beach people are all trainers (the project owner's request, 2026-12-05, to soften the climb to Chuck), our own teams at 33-36 with VS Seeker rematches (`.reclamation/route40_trainers.py`): Lass Ellen (MARILL, CLEFAIRY), Lass Naomi (STARYU, CORSOLA, SEEL), Pokéfan Harold (GRANBULL, URSARING), Youngster Owen (RATICATE, SANDSLASH, GRAVELER, HITMONLEE), Beauty Monica (FARFETCH'D, DODRIO).
- Past the edges of Route 40, Route 41 and Cianwood is open sea (Crystal's border block for these maps), not trees.
- SECRETPOTION reuses item 269 (Ruby and Sapphire's DEVON GOODS).
- Check it with `tools/scenarios/cianwood.txt`. Debug start `route40` (`roms/pokefirered-debug-route40.gba`): Olivine done up to the errand, at Olivine's west edge, POLIWHIRL with SURF and STRENGTH. Debug start `olivinegym` (`roms/pokefirered-debug-olivinegym.gba`): Cianwood done, Chuck beaten, AMPHY healed; outside Jasmine's Gym, team at 37-40.

**Closed or placeholder:**
- The Battle Tower gate on Route 40 is a shut house with a sign; its people talk about the Tower not being open.
- The Photo Studio's photographer takes no pictures (Crystal's go to the Game Boy Printer); he trades a CHINCHOU for a TENTACOOL.
- Chuck uses the BLACK BELT sprite; Eusine's Cianwood text is shortened from Crystal's and its battle lines are new; he uses FireRed's PSYCHIC class (Crystal's MYSTICALMAN).
- Mania's SHUCKLE has no nickname or Mania OT; Mania never asks for it back.

## Routes 38 and 39, Olivine City and the Lighthouse (built 2026-12-05)

**Scope chosen by the project owner:**
- Route 38 with its Ecruteak gate, Route 39 with Moomoo Farm, Olivine City and its buildings, the Lighthouse 1F-6F; stopping where Jasmine asks for medicine from Cianwood. Ecruteak's west road is open (its sign is gone).
- The outdoor maps (`tools/reclamation.py gen route38`, `route39`, `olivine`; `tools/gen/olivine.py`) from Crystal's terrain, cell for cell; the sea uses General's water; every sea rock (Crystal's breakwaters and boulders) is our one-cell rock, the middle of General's 2x2 rock without its dark square of shallows. The gate is Route 8's at Route 38's east end (32-39, 5-10). FireRed has no lighthouse, so the Lighthouse exterior is our own art (`gen lighthouse_tiles`, 56 metatiles and the one-cell rock appended to the Viridian City tileset; `renders/Lighthouse.png`): the lantern stands in the sea with the shore running on behind it, five floors with two windows each, and a stone base a floor high with the door. The Lighthouse floors and Jasmine's Gym (`gen olivine_interiors`) are Crystal's collision with Sprout Tower's tower tiles; each of Crystal's pits is a trigger dropping the player to the same spot one floor down.
- Trainers at Crystal's +10 (the project owner's choice for this stretch), all with VS Seeker rematches; Chad, Dana, Derek and Huey get Crystal's later teams. Wild grass +10.
- Gold's third battle (the project owner's team and scene): when the player steps up to the Lighthouse door (29,28), Gold calls out and runs in from out of view (21,22), battles (PIDGEOTTO 30, AIPOM 30, POLIWHIRL 31, and at 33 the middle form of the starter that beats the player's; losing costs nothing), then walks back off the way he came. He does not go into the Lighthouse. His hidden-at-start flag is set in `EventScript_ResetAllMapFlags`.
- Silver walks out from the Gym when the player first steps on (13,12), talks (Crystal's text) and leaves (no battle). Crystal's second trigger (13,13) is the Good Rod house's wall here.
- Moomoo Farm: the farmer explains; MILTANK needs three ORAN BERRIES (Crystal: seven BERRIES; with no berry trees, Route 38's and 39's fruit trees are ORAN BERRY balls); healed, the farmer sells MOOMOO MILK (¥500) and his wife gives TM44 REST (Crystal's TM13 SNORE is no TM in FireRed).
- Olivine: Pokémon Center (heal spot), Mart (Crystal's list without SURF MAIL), Café (HM04 STRENGTH), the GOOD ROD, Tim's ELEKID "VOLTY" for a KRABBY (holding a CHERI BERRY; Crystal's is a VOLTORB), the punishment speech house, the Gym (only the guide: Jasmine is at the Lighthouse). The Pokémon Center's fishing guru rates friendship like Goldenrod's rater.
- Lighthouse: Crystal's nine trainers, ETHER, RARE CANDY, SUPER REPEL, TM34 (Crystal's TM34 SWAGGER; ours is SHOCK WAVE), SUPER POTION, the hidden HYPER POTION; Jasmine and AMPHY on 6F (FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS). Music: the Lighthouse theme ported from Crystal (1F-5F), Violet's on 6F as in Crystal.
- MILTANK and AMPHAROS have their own overworld sprites (`tools/reclamation.py gen miltank_sprite`, `ampharos_sprite`; 16x16 like FireRed's Pokémon, three poses).
- Jasmine's overworld sprite is our own (`tools/reclamation.py gen jasmine_sprite`, a repaint of BEAUTY: brown hair with side tufts, white dress with green trim).
- The Route 38 gate's officer asks if you came all the way from Pallet Town in Kanto (Crystal's asks about New Bark Town).
- Check it with `tools/scenarios/olivine.txt`. Debug start `route38` (`roms/pokefirered-debug-route38.gba`): Morty beaten, on Route 38 by the gate, with one ORAN BERRY.

**Closed or placeholder:**
- The Port is shut (a sign: no ships sailing). Route 40 west is open; Jasmine's battle is built (see Cianwood).
- Olivine Gym uses the tower tiles.
- Olivine's sea has Crystal's water and fishing tables (+10; `tools/reclamation.py encounters` now writes fishing from Crystal's fishing groups, and town maps with no grass). The early maps got theirs on 2026-12-22.
- Jaime battles all day (Crystal: night only; no clock yet).
- The Lighthouse music: the project owner has heard it and it sounds good (2026-12-22).

## Ecruteak City, the Burned Tower and Morty's Gym (built 2026-12-05)

**Scope chosen by the project owner:**
- The city (`tools/reclamation.py gen ecruteak`, `tools/gen/ecruteak.py`) from Crystal's terrain, cell for cell, with FireRed building stamps on Crystal's footprints: Viridian's green house cut to 4 wide, Viridian's Mart, Gym and Pokémon Center, and Violet's Sprout Tower exterior for both towers. Route 37 connects below (its guard is gone).
- Pokémon Center (with a heal spot), Mart (Crystal's list), the ITEMFINDER house, the Lugia speech house, the Dance Theater: five Kimono Girls (LADY class, an Eevee evolution each, level 25); the gentleman gives HM03 SURF once all five are beaten. Surf works in Johto from the Fog Badge.
- BILL waits in the Pokémon Center. Talking to him sends him home; in his family's Goldenrod house he gives an EEVEE (level 25).
- The interiors (`tools/reclamation.py gen ecruteak_interiors`): Gym, Burned Tower 1F and B1F, Dance Theater, Tin Tower entrance, Wise Trio's room, from Crystal's collision with Sprout Tower's tower tiles.
- Burned Tower: Silver at (8,9) battles when you step beside him (team by starter, Crystal +4; every trainer named SILVER gets his battle music); then the floor gives way at (10,9) into B1F. Three steps up in B1F the three beasts cry and run (FLAG_RELEASED_THE_BEASTS); Eusine waits in B1F and leaves in a fade to black once talked to; 1F is empty after, as in Crystal, where Morty and Eusine have gone (his own overworld sprite: `tools/reclamation.py gen eusine_sprite`, a repaint of rich_boy with a purple suit, red bow tie, white cape). Items: HP UP, TM20 (stands in for ENDURE), the hidden ETHER and ULTRA BALL; Rock Smash rock and Strength boulder at Crystal's spots. Wild tables +8. Music: Ecruteak City, Burned Tower, Dancing Hall, ported from Crystal.
- Morty's Gym: the old man blocks the door until the beasts are released. The maze floor is all darkness; a step onto a pit drops the player back to the entrance (4,14) (the door's warning triggers, across row 16, use VAR_TEMP_2 so they can't switch the pits off). Four trainers and Morty, the FOGBADGE and TM30. Morty's team is the project owner's: HAUNTER 25, MISDREAVUS 26 (SPELL TAG), STANTLER 27, GENGAR 29 (SITRUS BERRY; ADR 0004).
- Held items for the earlier leaders (chosen 2026-12-05; each has a type booster or a berry, growing with the order): Falkner PIDGEY SHARP BEAK, NOCTOWL ORAN BERRY; Bugsy BUTTERFREE TWISTED SPOON (its CONFUSION), SCYTHER ORAN BERRY; Whitney MILTANK SILK SCARF (its STOMP).
- Tin Tower entrance: the sages push the player back until the player carries the CLEAR BELL (see The Tin Tower and Suicune).
- Check it with `tools/scenarios/ecruteak.txt`. Debug start `ecruteakgym` (`roms/pokefirered-debug-ecruteakgym.gba`): after the Burned Tower, at the Gym door.

**Closed or placeholder:**
- The Route 42 exit is closed with a bush and a sign (Route 38 opened with Olivine).
- The beasts' scene is short (they cry and vanish); RAIKOU and ENTEI then roam (see The Tin Tower and Suicune).
- Crystal's five houses without a door have none here either (a wall where the door would be).
- Morty's overworld sprite is his own (`tools/reclamation.py gen morty_sprite`, a repaint of Silver's: blond hair, purple headband and scarf, dark clothes); the Kimono Girls are LADY.
- The music (Ecruteak City, the Dance Theater, the Burned Tower's, which the Tin Tower shares): the project owner has heard all three and they sound good (2026-12-22).

## Union Cave (rebuilt 2026-12-05)

**Scope chosen by the project owner:**
- All three floors (`tools/reclamation.py gen union_cave`) from Crystal's collision, cell for cell (Crystal (x, y) is our (x, y), each floor 20x36), drawn with FireRed's cave tiles (General + Cave, Victory Road's rims) and General's pond water with a rocky lip (as Cerulean Cave).
- The floor is what a player can reach in Crystal: a flood from the warps under Crystal's rules. Crystal's unreachable lower floor is rock. Crystal's one-way cliff edges (UP_WALL, a wall on a cell's top edge) become a cliff face cell where there is floor or water above them; walls one cell thick become rubble.
- Crystal's round rocks are FireRed boulders (solid). The Strength boulder on B1F (7,10) blocks the way from the Ruins mouth at (3,11), as in Crystal. B1F's ledge at (13,10..11) is jumped east.
- The water on B1F and B2F needs Surf, as in Crystal; the ponds on 1F are scenery reached only by Surf too.
- Every trainer, item ball, ladder, the cave mouths and the Lapras are at Crystal's spots. Up ladders are whole (a ladder top on the cell above). Warp ids kept, so Route 32, Route 33 and the Ruins of Alph needed no change.
- Check it with `tools/scenarios/union-cave.txt`.

**Not checked:** surfing (no debug team knows Surf) and pushing the boulder (no Strength).

## Violet City trees beside the gate (fixed 2026-12-05)

- The two cut-off trees at the west edge beside the Route 36 opening, rows 19-20 and 25-26, are whole tree ends and bushes now (hand-edited `data/layouts/VioletCity/map.bin`).
- `map_data_rules.mk`: the maps object now depends on `data/layouts/*/*.bin`, so a hand-edited map.bin is rebuilt.

## Route 37 (built 2026-12-05)

**Scope chosen by the project owner:**
- The whole route (`tools/reclamation.py gen route37`) from Crystal's terrain, cell for cell; Route 36 connects below (its guard is gone). Crystal's ledges are moved one cell down (Crystal flags the cell you stand on, FireRed the cell you jump over).
- Psychic Greg at +8; Crystal's two ANN & ANNE trainers are one FireRed twins double battle (level 24), both with VS Seeker rematches.
- Sunny of Sunday is there every day (no clock yet) and gives the MAGNET once. The hidden ETHER, the sign, Route 36's music.
- Wild grass table (+8, Crystal's morning, day and night mixed), Headbutt trees (Route +8).
- Check it with `tools/scenarios/route37.txt`.

**Closed or placeholder:**
- Crystal's three fruit trees are left out (no berry trees yet).

## National Park and the Bug-Catching Contest (built 2026-12-05)

**Scope chosen by the project owner:**
- The park (`tools/reclamation.py gen national_park`, `tools/gen/park.py`) read from Crystal's terrain, cell for cell; the fountain is a pond. Both gates open: Route 36's west door and Route 35's top door. Map section NATIONAL PARK on the Town Map.
- Crystal's four trainers at +8 with VS Seeker rematches (School Kid Jack and Pokéfan Beverly get Crystal's later teams), TM28 DIG and a PARLYZ HEAL in balls, a hidden FULL HEAL, the QUICK CLAW teacher, her Persian (MEOWTH sprite), Crystal's other people. Wild grass at +8. Music: National Park and Bug-Catching Contest, ported from Crystal.
- The contest runs any time, as often as the player likes. Either gate's officer registers the player; only the first POKéMON enters (the officer holds the rest); 20 PARK BALLS; 20 minutes of the play-time clock; fighting is allowed; the player keeps one catch and is asked before switching. The contest is a separate map, `NationalPark_BugContest` (same layout, contest music, five of Crystal's ten contestants, bug-only grass at +8, encounter rate as Crystal's).
- START shows minutes and balls left and has RETIRE instead of SAVE. Fly and Teleport are blocked.
- In battle the menu is FIGHT / BALL*N* / POKéMON / RUN. A PARK BALL catches like a GREAT BALL and the caught POKéMON is recorded as in a GREAT BALL.
- Judging uses Crystal's formula; the contestants' scores are Crystal's scaled to the +8 levels plus a little chance. Prizes: SUN STONE, EVERSTONE, SITRUS BERRY (Crystal's GOLD BERRY), otherwise an ORAN BERRY. The results are read in the Route 36 gate whichever way the contest ends (time, balls, RETIRE, a gate, fainting).
- Code: `src/bug_contest.c`, `data/scripts/bug_contest.inc`, `include/constants/bug_contest.h`; the contest state is in memory only and is lost on reset (as there is no SAVE during it, nothing is lost that was saved).
- Check it with `tools/scenarios/bug-contest.txt`.

**Closed or placeholder:**
- No day-of-week schedule (no clock yet); Crystal runs it Tue/Thu/Sat.
- The PARK BALL is not an item: the BALL count lives only in the battle menu and START.
- (Checked 2026-12-22.) `tools/tests/check_bug_contest.py` plays the contest to each ending: first, second and third place and no place (SUN STONE, EVERSTONE, SITRUS BERRY, ORAN BERRY), a contestant's line to the winner, a full party (the catch goes to the PC) and fainting in battle (results in the gate, the POKéMON healed).

## Johto Town Map (built 2026-12-04)

- In Johto, the Town Map (wall maps, the TOWN MAP item) shows Johto: Crystal's Pokegear map drawn
  cell for cell in FireRed's Town Map tiles. Kanto and the Sevii Islands are as before.
- `tools/reclamation.py gen townmap` (`tools/gen/townmap.py`) writes the picture
  (`graphics/region_map/johto.bin`), which grid cell is which place
  (`src/data/region_map/region_map_layout_johto.h`) and the places' boxes in
  `region_map_sections.json`. Road cells go to the route that reaches them first along the
  roads, from Crystal's one landmark point per route. **Rerun it after adding a Johto MAPSEC**
  (they go before `MAPSEC_ONE_ISLAND`); a place shows on the map once its MAPSEC exists.
- Deferred: visited/unvisited colours for Johto dungeons (no world-map flags for them, so every
  dungeon icon shows as unvisited); dungeon previews (A on a dungeon) are off in Johto; no switching
  between the Johto and Kanto maps; the coastline is blocky, cell by cell like Crystal's.
- Scenario: `tools/scenarios/townmap.txt`.

## Route 36 (built 2026-12-04)

**Scope chosen by the project owner:**
- The whole route (`tools/reclamation.py gen route36`), linked to Route 35 below and Violet City to the east (Violet's west edge is opened at rows 21–24), the National Park gate and the Ruins of Alph gate. The Ruins gate is open and is the Ruins' north entrance: a gate front now stands at the top of the Ruins (door (8,5), `NORTH_GATE` in `tools/gen/ruins.py`).
- Crystal's Sudowoodo event: Floria by the odd tree walks off to the Flower Shop; after the player talks to her there, her sister lends the SQUIRTBOTTLE once the PLAIN BADGE is won; the SQUIRTBOTTLE on the tree starts a catchable level 28 Sudowoodo (Crystal's 20, +8), which is gone after the battle whatever the outcome. The tree is a drawn Sudowoodo overworld sprite (`gen sudowoodo_sprite`, OBJ_EVENT_GFX_SUDOWOODO) that shakes by turning.
- The SQUIRTBOTTLE is FireRed's unused WAILMER PAIL, renamed; its bag icon is still the pail, and using it from the bag does nothing (talk to the tree).
- The Rock Smash man gives **HM06** Rock Smash once the tree is cleared, not Crystal's TM08: in Gen 3 Rock Smash is HM06 and TM08 is Bulk Up (an exception to the same-number rule). Johto needs no badge for it.
- Arthur is there every day (no clock yet) and gives HARD STONE once. Psychic Mark and School Kid Alan (Crystal's Schoolboy) at +8 with VS Seeker rematches; Alan gets Crystal's later teams.
- Wild grass table (+8; Gold/Silver's Route 36 is level 12–15 against Crystal's 4–6, so the averaged levels span 12–23), Headbutt trees (Route +8).
- Route 36 uses Violet City's secondary tileset (ViridianCity) and no secondary metatiles of its own: a connected map is drawn with the current map's tilesets, and Violet's houses show from Route 36's east edge.
- Check it with `tools/scenarios/route36.txt`.

**Closed or placeholder:**
- The National Park gate is open (see National Park).
- Route 37's guard at the top is gone; Route 36 connects up to Route 37.
- No fruit tree (no berry trees yet). Suicune's sighting is built (see The Tin Tower and Suicune).

## Route 35 (built 2026-12-04)

**Scope chosen by the project owner:**
- The whole route, the Goldenrod gate (now open) and the National Park gate. The park is its own section.
- Crystal's nine trainers at +8 levels (Whitney's range), each with VS Seeker rematches; Bug Catcher Arnie, Crystal's phone-rematch trainer, gets Crystal's later teams. Officer Dirk battles at any time.
- Randy's errand: he gives KENYA, a level 18 Spearow (`src/kenya.c`, OT RANDY, no real mail: the letter is only in the text). The sleepy man on Route 31 takes Kenya and gives TM50; Randy then gives an HP UP. Gen 3's TM50 is Overheat and the Route 35 TM is TM04 Calm Mind (the same-number rule). Check it all with `tools/scenarios/route35.txt`.
- Wild grass and pond tables (+8), Headbutt trees (Route +8).

**Closed or placeholder:**
- The National Park gate is open (see National Park).
- Route 36's guard at the top is gone; Route 35 connects up to Route 36 (offset 0).
- No fruit tree (no berry trees yet).
- Firebreather Walt uses the BURGLAR class and portrait and walks as OBJ_EVENT_GFX_POKE_MANIAC; Officer Dirk is a PKMN RANGER with the policeman sprite, like Officer Keith.
- The west bank beyond the pond needs Surf, as in Crystal.

## Goldenrod City (built 2026-12-03)

**Scope chosen by the project owner:**
- The city, Pokémon Center, Whitney's Gym, Department Store (every floor and the roof), Flower Shop, Bike Shop, and the small houses (Name Rater, Happiness Rater, PP house, Bill's family).
- The Game Corner uses FireRed's slot machines and Coin Case, with Crystal's prize counter converted. There is no card flip.
- The Bike Shop owner only chats: the player still has the Kanto Bicycle, because key items survive the Theft.
- **VS Seeker:** a Pokémon Center aide gives it, and every Johto trainer built so far (Routes 29–34) has Kanto-style rematch teams. Rematch tiers 2–4 unlock at Johto badges 4, 6 and 8; the levels rise again at the Johto League and at the Reclamation (see The Johto League). Check it with `tools/scenarios/goldenrod-vs-seeker.txt`.

**Closed or placeholder:**
- (2026-12-09: the Magnet Train station is built, see The Magnet Train.) Radio Tower, the Underground (both huts) and the Magnet Train station were locked doors with sign text. The Radio Tower uses Celadon's condo style, and no Magnet Train rails are drawn.
- Bill is away from his family's house until the player meets him in Ecruteak; then he gives an EEVEE there.
- The Flower Shop lends the SQUIRTBOTTLE (see Route 36); Floria comes and goes as in Crystal.
- Her overworld sprite (OBJ_EVENT_GFX_WHITNEY) is drawn.
- The map sections GOLDENROD_CITY and ROUTE_35 live in `src/data/region_map/region_map_sections.json`. The `.h` files are generated and git-ignored.
- Events were written by the untracked `.reclamation/goldenrod_city.py` and `.reclamation/goldenrod_interiors.py`; the committed files are the source of truth (ADR 0005).

## Route 34 (built 2026-12-03)

**Scope:**
- The whole route, including the Day Care, Officer Keith and Camper Todd.
- The Day Care works fully on FireRed's system (two Pokémon, they gain EXP, eggs and breeding), with Crystal's people and text.
- Officer Keith battles at any time, since there is no day and night yet.
- The Ilex gate guard is gone; his flag 0x322 became FLAG_HIDE_ROUTE34_DAY_CARE_MAN. Route 34 connects north to Goldenrod (offset −10).

**Placeholders:**
- Officer Keith uses the PKMN RANGER class and portrait.
- Pokéfan Brandon walks as OBJ_EVENT_GFX_FAT_MAN.
- The Day Care yard does not show the deposited Pokémon (Crystal does).
- The Day Care house is a Pallet house outside and Four Island's Day Care inside.
- The Trainer Tips sign gives a Day Care tip instead of Crystal's berry-tree tip, because there are no berry trees.

## Ilex Forest

- **ERIKA at the shrine (the project owner, 2026-12-16):** she foreshadows CELEBI. The first time the player passes below the shrine (10,26), from either side, before the Reclamation's credits, she is praying there; she tells of the protector who wanders through time, says she heard what TEAM ROCKET did, wishes the player luck in bringing the Stolen Party home, and leaves to the west. FLAG_MET_ERIKA_IN_ILEX_FOREST. Check: `tools/scenarios/erika-shrine.txt`. The wording is the agent's*.
- **The GS BALL and CELEBI (built 2026-12-16),** Crystal's event. The plan's choices were approved by the project owner; * marks the agent's own details. VAR_CELEBI_SCENE:
  - 0: after the Reclamation's credits the attendant of GOLDENROD's POKéMON CENTER meets the player at the door with the GS BALL (item 285, was STORAGE KEY; icon by `tools/reclamation.py gen gs_ball_icon`).
  - 1-3: KURT takes it to check. Crystal's one day becomes "until the player has left Azalea Town" (`TryFinishKurtsCheck` in `src/celebi.c`).
  - 4-5: it shook; he runs out and gives it back in front of his house, where he stays. The forest is restless: dark* (Crystal's trees sway), the Lass by the shrine, the teacher in the Route 34 gate's passage with a warning. She warns once per visit and lets the player by*.
  - 6: the GS BALL is in the shrine, and CELEBI flies down (`DoCelebiFlight`). Level 70, no item, with RECOVER, ANCIENTPOWER, FUTURE SIGHT and HEAL BELL: its own moves at that level include PERISH SONG, which could faint it before it is caught.
  - Caught: KURT walks up and speaks; gone for good. Run from: back on the next visit. Knocked out: gone until a win at either LEAGUE (KURT hints at it*).
  - The story gates on the variable, not the item. FireRed's own CELEBI sprite is used.
  - Playtest scenario `celebi` (outside the Center). Checks: `tools/scenarios/celebi.txt` (the whole quest), `tools/tests/check_celebi.py` (the three endings).
- (Done 2026-12-22.) The Route 34 gate's BUTTERFREE has its own walking sprite (OBJ_EVENT_GFX_BUTTERFREE, `gen butterfree_sprite`, hand-drawn in the shared blue palette). Both are checked by `tools/tests/check_stand_in_pictures.py` and shown by `tools/scenarios/silver-wing-butterfree.txt`.
- Fishing: Crystal's pond group, since 2026-12-22.
- **Settled on 2026-12-02:**
  - The Headbutt man teaches Headbutt once, as a move tutor (TUTOR_MOVE_HEADBUTT = 15, learned by Crystal's TM02 list).
  - Wild levels are Crystal's +8, and Wayne's are Crystal's +7.
  - The gate teacher's TM12 is Gen 3's TM12, Taunt (the same-number rule).

## Headbutt trees (`src/headbutt_tree.c`)

- One `sHeadbuttMaps` entry per map, each with its own level bonus. The lists hold Crystal's level 10, and the level is 10 plus the map's LEVEL_BONUS.
- You press A on a tree; there is no party-menu field move. The screen shakes instead of the tree wobbling.
- **Done:** Ilex Forest (Forest +8), Azalea (Town +8), Route 33 (Town +8), Route 46 (Canyon +0), Routes 29–31 (Route +0/+1/+2), Route 32 (Kanto +6), Route 34 (Route +8). Heracross is catchable, but only from rare trees.
- **Also done:** Route 35 (Route +8), Route 36 (Route +8), Route 37 (Route +8).
- **To add as maps are built:** Routes 38–39 (Route), 42 (Town), 43 and the Lake of Rage (Lake), 44–45 (Canyon).

## Ruins of Alph

- **Done:** all four puzzles, each dropping the player into the Inner Chamber; wild UNOWN there, A–K, L–R, S–W and X–Z, one group for each puzzle; the four walls (ESCAPE ROPE, WATER STONE, FLASH, HO-OH in front) with an item room and a word room behind each; the scientists' lines, and the BELDUM for all 26 letters.
- **Checks:** `tools/reclamation.py check ruins` (KABUTO's puzzle from a fresh game), `tools/tests/check_ruins_all_four.py` (all four puzzles, HO-OH's wall, the scientists), `tools/scenarios/unown-prize.txt`. The other three walls and all the rooms were walked by the playtest supervisor (#77, 2026-12-23).
- Until 2026-12-23 this file, README.md and the release notes' draft still said only KABUTO's puzzle worked.
- The Ruins have not been play-tested by the project owner yet.

## The Theft and the PC

- The Sealed boxes are done (game commit 0a1cb180a). Boxes below `stolen.sealedBoxCount` are hidden while FLAG_LOCKOUT_ACTIVE is set, so the Reclamation only has to clear that flag for them to come back.
- The PC is switched off only if every box was sealed.
- DEPOSIT during the Lockout (issue #74, 2026-12-13): the box chooser once opened on BOX1, a sealed box, so a POKéMON deposited with A at the offered box was hidden until the Reclamation. It now opens on the current box, which is never sealed (outside the Lockout too: FireRed itself always offers BOX1). LEFT and RIGHT in the chooser, the box a caught POKéMON is sent to, and the box list already skipped sealed boxes. Check: `tools/scenarios/pc-deposit-lockout.txt` on the `reclamation` start (deposit, leave the PC, withdraw).
- The Reclamation's design is ADR 0006.

## The Magnet Train (built 2026-12-09)

The project owner's (2026-12-09): the way between KANTO and JOHTO once the credits have rolled. Where the choices below are not marked, they are the agent's.

**Built:**
- One station room (`tools/reclamation.py gen magnet_train`, `tools/gen/magnettrain.py`), Crystal's cell for cell, used by two maps: `GoldenrodCity_MagnetTrainStation` and `SaffronCity_MagnetTrainStation`. The hall is FireRed's office look (the Radio Tower's). FireRed has no train: the wall, platforms, track, train, fence, gate and seats are Crystal's own pixels in colours of ours (`gTileset_MagnetTrain`, a copy of the Condominiums tileset with those tiles added).
- GOLDENROD's station door, a locked door with a notice until now, opens. SAFFRON has no station in FireRed: the west house of its north-west row (Crystal's station stands in that corner) gets a door and a sign.
- The officer stands in the fence's gate. Before the credits (VAR_RECLAMATION_SCENE under 6) the train is "not in service". After: "Will you ride?"; YES and he steps aside, the player walks to the train's door and in, the ride plays, and the player walks off the train in the other city. No PASS is needed: he simply lets the player board (the project owner, 2026-12-09: he does not call the player CHAMPION).
- The ride (2026-12-16, the project owner asked for it; `src/magnet_train.c`, pictures by `tools/reclamation.py gen magnet_train_ride`): Crystal's scene. The train slides in, keeps pace with the screen while trees and fences run past and the player (either gender) looks out of its window, then pulls ahead; about seven seconds. It runs right towards SAFFRON and left towards GOLDENROD. The agent's choices: FireRed's trees in place of Crystal's bushes; a taller, lit window, since FireRed's player is bigger; the train stops in the middle of the wider screen; the player stands still (Crystal's walks on the spot).
- The train parked in the stations is drawn as in the ride (2026-12-16): the same lit window, empty here, and the track's colour beside its nose (it had blue corners).
- The ride's music is Crystal's Magnet Train jingle on FireRed's instruments (MUS_MAGNET_TRAIN; `tools/reclamation.py music ... --profile firered-magnettrain`: PSG arpeggios and bass, trumpets, the drum kit). It does not loop: the scene is timed to it. The project owner has heard it and likes it (2026-12-16).
- Crystal's people: the PRESIDENT in GOLDENROD's hall, the GYM GUY and a woman in SAFFRON's.
- Playtest scenario `magnettrain` (MAGNET TRAIN in the picker): the `reclamation` start with the story done (the Reclamation won, the credits rolled, MOM seen, the old team in the PC, KANTO open), outside GOLDENROD's station. `tools/scenarios/magnet-train.txt` rides both ways and walks out into each city.
- RECLAMATION and MAGNET TRAIN start with HM01–HM09 and all Johto Fly destinations marked visited. Typhlosion knows Cut, Ampharos knows Flash, Gyarados knows Surf, Waterfall, and Whirlpool, Sudowoodo knows Strength and Rock Smash, and Noctowl knows Fly. Ride the Magnet Train to switch regions.
- Debug starts now have SAFFRON as it is once Silph Co is freed (its Rockets were still standing there).

**Placeholder or open:**
- SAFFRON's station looks like the house beside it; it has no station building of its own.
- The train is Crystal's drawing recoloured: four shades, flatter than FireRed's art around it.
- No PASS; Crystal's comes from COPYCAT for her lost doll.
- GOLDENROD's map still draws no rails outside the station.

**Not checked in play:** walking to SAFFRON's station from elsewhere in KANTO; the ride with the old team in the party.

## The way home (built 2026-12-09)

The project owner's (2026-12-09): after the Reclamation PROF. OAK and LANCE meet the player outside the hideout and take them home to PALLET TOWN; it is an offer, not forced; the credits roll at home; MOM has a scene. Every line is the agent's, to be adjusted after play.

**Built:**
- Outside MAHOGANY's shop (the hideout's way out), the first time out after the Reclamation: OAK walks up (LANCE called him; he is sorry the trip cost the player everything, and proud of what they did from nothing), LANCE says TEAM ROCKET is finished in JOHTO, and OAK asks "Shall we go home?". NO: OAK, LANCE and DRAGONITE wait there and either asks again. YES: LANCE's DRAGONITE carries all three to PALLET TOWN.
- PALLET TOWN, in front of the player's house: OAK's welcome, LANCE flies back to the LEAGUE ("grown restless without its CHAMPION"), OAK says KANTO's GYM LEADERS have been training and the LEAGUE is not what it was (the hook for version 2), and walks to his LAB. The team is healed, the game is saved (`special HomecomingSave`, as the Hall of Fame saves before FireRed's credits) and FireRed's credits roll, unchanged.
- The credits end in a reset, as FireRed's do. CONTINUE starts in front of the house. The playtest ROM, which otherwise starts its scenario afresh on every launch, goes on from that save this once (`src/main.c`).
- The first time into the house MOM welcomes the player home and rests the team.
- VAR_RECLAMATION_SCENE goes on: 4 the offer heard and put off, 5 flown to PALLET, 6 the credits have rolled, 7 MOM has welcomed the player.
- Check: `tools/scenarios/homecoming.txt` (MAX beaten with the cheat, then all of the above through the credits and MOM).

**Placeholder or open:**
- The credits are FireRed's own staff roll with FireRed's pictures; nothing in them names this hack.
- The credits music starts when the screen fades, not timed to the roll as FireRed's Plateau scene is.
- If the player puts the offer off, OAK and LANCE wait in MAHOGANY for good; nothing else takes the player home but the walk.

**Not checked in play:** saying NO and coming back; the scene when the player leaves the shop by a way other than its door (there is none today); a release build's title screen and CONTINUE after the credits (only the playtest ROM's was run).

## A surprise from Max

[Implementation and playtest notes](surprise-spoilers.md) contain spoilers for Louie.

## The Reclamation (built 2026-12-09)

Its place in the story is the project owner's (2026-12-09): the Rocket hideout under Mahogany's shop, reopened; and after the battle MAX still refuses to give the team back, until GIOVANNI himself walks in and orders him to return the POKéMON and items. The lead (LANCE), MAX's and GIOVANNI's reasons and every line are the agent's, to be adjusted after play.

**Built:**
- The lead: the first Johto Hall of Fame sets VAR_RECLAMATION_SCENE 1. The player comes out in the Plateau's POKéMON CENTER and LANCE walks up: he missed the League because he has followed MAX since the Radio Tower, and has found him in GIOVANNI's old office under MAHOGANY's shop (this settles where Lance was during the League). His DRAGONITE carries the player to MAHOGANY TOWN (below the shop's door) if they say yes. He stays in the Center, offering the flight, until the Reclamation is won (VAR 2).
- The hideout is as the player left it: empty, its doors open. MAX stands at GIOVANNI's desk (TeamRocketBase_B3F (8,3)) only while VAR_RECLAMATION_SCENE is 2. Walking through the office door starts the scene: MAX is calling GIOVANNI on the radio ("We have the CHAMPION's POKéMON"), turns, and battles (TRAINER_EXECUTIVE_MAX_RECLAMATION with the Stolen Party, ADR 0006: the ace last, the refusals, two FULL RESTOREs and a REVIVE).
- A loss costs nothing: the party is healed and the player is put outside the office door, MAX back at the desk, to walk in again.
- After the win MAX refuses ("They are in my POKé BALLS. TEAM ROCKET keeps what it takes."). GIOVANNI walks into his own office: he heard the broadcast, came to see what had become of his TEAM ROCKET, and found a thief who cannot command what he stole; he lost to the player in his own GYM and gave his word that TEAM ROCKET was finished. He orders MAX to return everything. MAX obeys and leaves; GIOVANNI tells the player it is a debt paid, not kindness, that KANTO has not stood still, "…Neither have I", and leaves.
- Then the Lockout ends (`TheftReturnEverything`: the Stolen Party to the first free PC slots, the Sealed boxes, bag, TMs and money back), and KANTO opens (FLAG_HIDE_KANTO_BLOCKERS, VAR_KANTO_OPEN 1, ADR 0011; VAR_RECLAMATION_SCENE 3). The Plateau's League door then leads to Kanto's League.
- The test room (ReclamationRoom) is gone. Debug start `reclamation` (RECLAMATION in the picker): the Theft done on the BLAZE test team, the Typhlosion Johto team (57-64, trained EVs, RED GYARADOS), eight Johto badges, the League won and LANCE heard, below the office door at TeamRocketBase_B3F (10,10).
- Checks: `tools/scenarios/reclamation.txt` (the battle with its refusals, then the ending), `reclamation-giovanni.txt` (the ending as a clip), `reclamation-lance.txt` (the lead, the flight, the shop's stairs), `reclamation-loss.txt` (a loss), `tools/tests/check_max_sprite.py` (MAX's sprite, now compared only where it draws), `tools/reclamation_trials.py` (the fight many times: 4 of 4 with the start's bag on 2026-12-09).

**Placeholder or open:**
- The hideout is empty on the way down: no Rockets have come back with MAX.
- GIOVANNI is FireRed's walking sprite and has no battle; what "Neither have I" leads to in KANTO is version 2's.
- The refusal lines' wording (ADR 0006).
- The way home follows (see The way home). HO-OH is built (see The RAINBOW WING and HO-OH). The VS Seeker's fifth step and the Johto League's rematch teams are settled (see The Johto League).

**Not checked in play:** walking the hideout's three floors from the shop to the office after the League (each floor was walked when it was built; the scenario starts at the office door); LANCE's scene straight after a real Hall of Fame (the scenario sets the var and warps to the spot); the summons ROM.

## Johto battle portraits and Executive Max's look (2026-12-06)

- Gold, Silver, Eusine, all eight Gym Leaders, Will and Karen have their HeartGold/SoulSilver portraits (`tools/reclamation.py gen trainer_pics`, ADR 0010); every Gold, Silver and Gym Leader battle uses them. Eusine, Will and Karen's portraits wait for their battles.
- Executive Max has his own portrait and walking sprite (`gen max_pic`, `gen max_sprite`, OBJ_EVENT_GFX_EXECUTIVE_MAX with its own palette), from the project owner's generated pictures in `tools/gen/max/`: a black suit, olive tie, white flower, no Rocket uniform. Used in Slowpoke Well and the Reclamation room.

## Still open, everywhere
- Trainer ids go up to 1279 (raised 2026-12-06 from 1023): ids from 768 up keep their beaten flag in SaveBlock1's `extraTrainerFlags` (512 bits), and FireRed's unused secret-base trainer id moved from 0x400 to 0x500, past them. The last id used is 1021 (TRAINER_EUSINE_CIANWOOD); checked with a trainer at 1270.

- (Done 2026-12-22, issue #55.) Once PROF. ELM has given the JOHTO starter, the trainer card shows two rows of badges, KANTO's over JOHTO's (Crystal's badge pictures in FireRed's greys; the word BADGES gives up its row, as on Emerald's card; `tools/reclamation.py gen trainer_card`, `tools/tests/check_trainer_card.py`). Until then it is FireRed's card with one row (the project owner, 2026-12-22). The badge count on the Continue and Save screens adds both regions' (up to 16), the project owner's rule.
- **Hidden items (2026-12-22).** The nineteen of Crystal's hidden items that had been left out of JOHTO are in (and MT. MORTAR's last two with its second part) (`tools/reclamation.py gen hidden_items`, `tools/gen/hiddenitems.py`: one table; the pass runs after every generator, as `tree_edges` does). Their flags are offsets 233-253 from `FLAG_HIDDEN_ITEMS_START` (0x4D1-0x4E5, unused by FireRed); offsets 254 and 255 are the last two free. Where a map is Crystal's cell for cell the item is at Crystal's cell; on the early hand-made maps the agent placed it by eye at the matching spot (ROUTE 30, VIOLET CITY, ROUTE 32's two, AZALEA TOWN, the UNDERGROUND's three). Check: `tools/tests/check_johto_left_out.py` picks up every one.
- **Fishing on the early maps (2026-12-22).** NEW BARK TOWN, CHERRYGROVE, VIOLET and ECRUTEAK CITY, ROUTES 30, 31, 32, 34 and 35, the UNION CAVE's three floors and ILEX FOREST have Crystal's fishing groups (`tools/reclamation.py encounters`), every rod capped at the strongest wild POKéMON in the grass there plus three (`FISHING_CAP`; the towns take the route beside them): 7, 9, 11 and 27 in the towns, 9, 11, 17, 24 and 25 on the routes, 17, 19 and 33 in the cave, 18 in the forest. The same run gave the four towns and ROUTES 30-32 Crystal's SURF tables (15-26), which they lacked. The NATIONAL PARK's pond has none (Crystal's fountain cannot be fished).
- **The trainer card's title (2026-12-22).** Once BLUE is beaten on MT. SILVER and the credits have rolled (`VAR_MASTERS_LEAGUE` 6), the card shows POKéMON MASTER in small letters under the name. The agent's choice of place and wording.
- Johto trainers other than Gold, Silver, the Gym Leaders and Max use FireRed class portraits. Kept (the project owner, 2026-12-22).
- (Done 2026-12-22.) The Mystery Egg: see PROF. ELM's two gifts, near the top.
- (Done 2026-12-22.) Crystal's rival battle in MT. MOON is LEAF's: `docs/masters-league-plan.md`, "LEAF".
- Route 46's trainers were raised to Clair's range when Route 45 was built (2026-12-07, ADR 0004).
- Day and night: see the clock, below. Wild POKéMON by the hour, its third stage, come in the update after v1.0.0 (the project owner, 2026-12-23, #56).
- (Done 2026-12-23, overnight before the freeze.)
  - **HM07 WATERFALL** lies on the ICE PATH's second patch of ice, the way to the League needs it, and nobody said where it is. With the RISINGBADGE CLAIR now does (the agent's line), only to a player without it: `tools/tests/check_waterfall_hint.py`. The FAQ lists where every HM is in JOHTO.
  - Four lines were cut off at the right of their box or nearly so (ROUTE 39's TRAINER TIPS, CLAIR's and JASMINE's statues, KYLE): `tools/tests/check_text_width.py` measures all of ours.
  - `tools/tests/check_scenes.py` begins every scene of ours from every way into its map and loses every story battle: no way to be stuck was found (735 ways in, 100 battles).
  - **SUICUNE** in the Tin Tower could never be battled again once the player ran from it and left, or lost to it (a blind playtest, #77). It now waits within reach on every visit, and after a loss the whole scene plays again, EUSINE with it, as in Crystal: `tools/tests/check_suicune.py`. Our other one-off wild battles were read for the same fault; none has it.
  - **Surfing in Johto meets half as many wild POKéMON** (the project owner, after the playtests in #84): Crystal's own rates, 6, 4 and 2 percent a step, where ours were 13, 8 and 4. OLIVINE to CIANWOOD is about 4 battles instead of 8. Grass, fishing and FireRed's own maps are unchanged.
  - ILEX FOREST's treetops are drawn beneath people, as FireRed's are. Over people, they hid the FARFETCH'D at two of its ten spots, two item balls and a Trainer: `tools/tests/check_hidden_people.py`.
  - Five townspeople kept saying what the story had made untrue: AZALEA's old man (a blind playtest, #77), the old man and the FISHING GURU at the LAKE OF RAGE, and the attendants of ROUTE 35's and ROUTE 43's gates. Each now has Crystal's second line: `tools/tests/check_story_lines.py`. Crystal's lines about the phone, the days of the week and the MAGIKARP contest stay out, as those are not in the game.
  - GOLDENROD DEPARTMENT STORE's elevator said "Now on: 1F" from every floor (a blind playtest, #77). It now names the floor you came from and starts its list there, as Celadon's does: `tools/tests/check_elevators.py`.
  - GOLDENROD's coin clerk said "Welcome to ROCKET GAME CORNER!" (a blind playtest, #77): it used CELADON's script. It now says "Welcome to the GAME CORNER!", as in Crystal: `tools/tests/check_coin_clerks.py`. The other scripts Johto borrows from Kanto's towns (television, bicycle, vending machine, slot machines, Name Rater, Move Deleter) were read and name no place.
  - A surfer could step ashore behind BLACKTHORN GYM's roof, where only a cap showed and the game seemed frozen (a blind playtest, #77; SURF got them off). The roof's top row is now solid. No other shore of Johto's hides the player: `tools/tests/check_hidden_land.py`.
  - **The TIN TOWER, the LIGHTHOUSE and the RADIO TOWER show the floor** on each arrival, "TIN TOWER 3F" up to "TIN TOWER ROOFTOP" (the project owner, 2026-12-23: players lost their way in all three). The RADIO TOWER is part of GOLDENROD CITY on the map, so `map_name_popup.c` gives it its own name: `tools/tests/check_tower_floors.py`.
  - Asked and left as they are (the project owner, 2026-12-23): the caves' encounter rates, and no hint in OLIVINE CITY about where to go after JASMINE.
- (Reviewed 2026-12-23, playtests of issue #77; nothing changed in the game for these.)
  - **MAX's refused orders** are not too easy to miss for a person: each line stays a full second after it prints and no button skips it; with two turns a POKéMON a player sees about two from the first five, the ace refuses 80% of its turns, and MAX says "They held back. For you." The AI players skipped past them.
  - **"Previously on your quest"** after the homecoming's credits shows the hideout, because the battle there is the last event FireRed records; the save is in PALLET TOWN.
  - **ROUTE 29's ledges** (88 steps from east to west, one ledge) and the **UNION CAVE** (61 steps) are passable and Crystal's. **The ICE PATH's 1F** stopped three of three blind AI players; its map stays, and MAHOGANY's old man now names the way. A person should try all three.
  - **GOLDENROD's GYM** is not shut by SAMANTHA and VICTORIA: with both stopped in the way WHITNEY is still reached by the west side.
- (Done 2026-12-23, from the playtests of issue #77.) PROF. ELM heals the POKéMON until the Mystery Egg is brought back, as he always said he would. MAHOGANY's old man has Crystal's second line once the hideout is cleared, and between the RADIO TOWER and CLAIR's badge one (the agent's) that names ROUTE 44, the ICE PATH and BLACKTHORN CITY. Checks: `tools/tests/check_elm_heals.py`, `check_mahogany_gramps.py`.
- (Done 2026-12-23, #109.) MEW (after BLAINE, above), the second MT. MOON fossil (BROCK's prize), ESPEON and UMBREON: by our count all of the first 251 can now be had in one save.
- **The clock** (the project owner, 2026-12-23, #56, stage 1): the cartridge has no clock chip, so `src/clock.c` reads the time from the play time the save keeps. A day is two hours of play (the agent's choice), a new game starts at 10:00, and OPTION's TIME moves it by whole hours. The shift is kept in `localTimeOffset`, which FireRed never used, so no save changes shape (ADR 0003). Morning 4:00, day 10:00, evening 17:00, night 20:00. EEVEE with friendship 220 becomes ESPEON from 4:00 to 20:00 and UMBREON after. At 999:59 of play the clock stands still, and TIME still moves it. Checks: `tools/tests/check_clock.py`, `check_trade_evolutions.py`, `check_saves.py`.
- **Evening and night colors** (the project owner, 2026-12-23, #56, stage 2): `src/field_tint.c` changes the colors on their way to the screen, outdoors only and in all of KANTO, JOHTO and the SEVII ISLANDS. Evening comes from 17:00, night is full at 20:00, dawn is 4:00 to 6:00; the shades are the agent's. Windows keep their colors; caves and buildings do not change, forests do, and lamps and windows are not lit. A battle's own background is the same at every hour. It takes 12 of VBlank's 68 lines. Checks: `tools/tests/check_field_tint.py`, `tools/scenarios/day-and-night.txt`.
- (Done 2026-12-23, issue #77.) **A battle in a step-on scene could wait forever** (GOLD at the Olivine Lighthouse, found in a playtest). FireRed's script for battles without an intro first played a movement on whoever was talked to last (`VAR_LAST_TALKED`); a walking person with the same number, frozen in mid-step by the scene, never finished it. The movement only reveals disguised Trainers, of which there are none, so it is gone from `EventScript_DoNoIntroTrainerBattle`. `tools/tests/check_scene_battles.py`.
- (Checked 2026-12-22, issue #101.) **Original FireRed 1.0 saves load as they are:** no flag, variable, item, species, move, trainer or map number has moved, and our data is in space FireRed left unused. A rematch won in FireRed is not recorded there, so it must be won again for the Summons. Check: `tools/tests/check_saves.py`, story `firered`.
- (Done 2026-12-22.) ROUTE 30's sign to MR. POKéMON's house says UP THE PATH TO THE RIGHT, not Crystal's STRAIGHT AHEAD: three of four blind playtesters missed the gap beside it (issue #77).
- (Done 2026-12-22, for the first release.) **The version** is on the main menu, at the right of CONTINUE (issue #115): `gText_ReclamationVersion` in `game/src/strings.c`; `release.yml` refuses a tag that differs. A game with no save goes straight to NEW GAME, as FireRed does, so it shows once there is a save.
- (Done 2026-12-22.) **A research note** lies on the lower bench of the laboratory in TEAM ROCKET's hideout, B3F: the subjects behave oddly near their original TRAINER (issue #67; the agent's choice of this hint alone, and lines).
- (Done 2026-12-22.) **Beating MAX in the SLOWPOKE WELL** (issue #48): KURT, who saw it, gives five LUXURY BALLs, and MAX mentions it in the RADIO TOWER. The gift and lines are the agent's. Check for this and the note: `tools/tests/check_early_win.py`.
- (Done 2026-12-22.) **A PC too full for the Stolen Party** (issue #113): with fewer than six free places of 420, the Reclamation's scene hung for good. Those with no place now wait and come when the PC is next opened with room; a line says so. Check: `tools/tests/check_full_pc.py`.
- (Done 2026-12-22.) `tools/reclamation.py gen check` is clean again: six files had drifted from their generators. Four generators were behind the game (LANCE in the DRAGON'S DEN, the RUINS' north door arriving on the gate's mat, the DANCE THEATER's stage as floor, ECRUTEAK's tower stamp picking up VIOLET's mended trees); Max's two pictures differed only in how the file was packed. Run `gen check` after editing a generated file by hand.
- (Checked 2026-12-22, issue #83.) CHUCK's Gym cannot shut the player in. `tools/tests/check_chucks_gym.py` tries every push from every boulder arrangement that can come about (up to 426), for every place the three trainers who walk can stop: the door is always in reach. Pushing the centre boulder first does spoil the puzzle (it ends against the wall beside LUNG, as in Crystal); leaving the Gym and coming back puts the boulders back, seen in the emulator.
- (Done 2026-12-22, issue #59.) The Reclamation's scenario reaches the win again (it fights on until the battle is over, whatever MAX's items do), and `tools/tests/check_reclamation.py` plays it and fails unless the Lockout is over, MAX gone, KANTO open, the money right (3000 + 47000 + his prize of 2048), the Johto team in the party, the Stolen Party in box 1 beside the three from before, and the bag returned.
- (Done 2026-12-22.) **Cut trees at map edges.** The lint's 204 "cut tree" findings were real and as old as the 18 early Johto maps they were on (the rule was added on 2026-12-06, after those maps): trees sliced in half where a map's top or bottom row met the forest or sea past its edge. `tools/reclamation.py gen tree_edges` (`tools/gen/treeedges.py`) mends them: it swaps a cut tree piece for the one that ends the tree, or plants a whole tree on the map's two edge rows (319 cells; CHERRYGROVE's and OLIVINE's sea lost its two bottom rows, ROUTE 38 a row of grass). It runs after every generator, so a redrawn map is mended again. 35 cuts with no room for a tree (a roof, a person or a path at the edge) are in the lint's on-purpose list. The lint is at zero for every map.
- PROF. OAK's last battle, stage 7 (tuning): after the project owner has fought him. The recovery team's battles ran long in the trials (a median of 82 turns). See docs/oak-battle-plan.md.
- The Masters League's lines are the agent's; the project owner will say what to change while playing through it.
