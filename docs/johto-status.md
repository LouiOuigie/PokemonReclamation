# Johto: what is built, what is a placeholder, what waits

A living list, newest areas first. Update it in the same change that builds, replaces or defers something. Decisions that are hard to reverse go in `docs/adr/` instead.

## Union Cave (rebuilt 2026-12-05)

**Scope chosen by the project owner:**
- All three floors (`tools/tbd.py gen union_cave`) from Crystal's collision, cell for cell (Crystal (x, y) is our (x, y), each floor 20x36), drawn with FireRed's cave tiles (General + Cave, Victory Road's rims) and General's pond water with a rocky lip (as Cerulean Cave).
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
- The whole route (`tools/tbd.py gen route37`) from Crystal's terrain, cell for cell; Route 36 connects below (its guard is gone). Crystal's ledges are moved one cell down (Crystal flags the cell you stand on, FireRed the cell you jump over).
- Psychic Greg at +8; Crystal's two ANN & ANNE trainers are one FireRed twins double battle (level 24), both with VS Seeker rematches.
- Sunny of Sunday is there every day (no clock yet) and gives the MAGNET once. The hidden ETHER, the sign, Route 36's music.
- Wild grass table (+8, Crystal's morning, day and night mixed), Headbutt trees (Route +8).
- Check it with `tools/scenarios/route37.txt`.

**Closed or placeholder:**
- A guard at the top turns the player back from Ecruteak City (triggers (7..12,1)); remove him and add the north connection when Ecruteak is built. The ledge at the top right (into the east pocket) is reachable only past him.
- Crystal's three fruit trees are left out (no berry trees yet).

## National Park and the Bug-Catching Contest (built 2026-12-05)

**Scope chosen by the project owner:**
- The park (`tools/tbd.py gen national_park`, `tools/gen/park.py`) read from Crystal's terrain, cell for cell; the fountain is a pond. Both gates open: Route 36's west door and Route 35's top door. Map section NATIONAL PARK on the Town Map.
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
- Not seen yet in a test: winning a prize place (the 1st-place branch and the contestants' "won" lines), losing the contest by fainting in battle (fainting from poison was checked), a full party when the catch is given (it goes to the PC).

## Johto Town Map (built 2026-12-04)

- In Johto, the Town Map (wall maps, the TOWN MAP item) shows Johto: Crystal's Pokegear map drawn
  cell for cell in FireRed's Town Map tiles. Kanto and the Sevii Islands are as before.
- `tools/tbd.py gen townmap` (`tools/gen/townmap.py`) writes the picture
  (`graphics/region_map/johto.bin`), which grid cell is which place
  (`src/data/region_map/region_map_layout_johto.h`) and the places' boxes in
  `region_map_sections.json`. Road cells go to the route that reaches them first along the
  roads, from Crystal's one landmark point per route. **Rerun it after adding a Johto MAPSEC**
  (they go before `MAPSEC_ONE_ISLAND`); a place shows on the map once its MAPSEC exists.
- Deferred: Fly destinations in Johto (until Fly is in reach); visited/unvisited colours for
  Johto towns and dungeons (no world-map flags yet, so every name shows as a route and every
  dungeon icon as unvisited); dungeon previews (A on a dungeon) are off in Johto; no switching
  between the Johto and Kanto maps; the coastline is blocky, cell by cell like Crystal's.
- Scenario: `tools/scenarios/townmap.txt`.

## Route 36 (built 2026-12-04)

**Scope chosen by the project owner:**
- The whole route (`tools/tbd.py gen route36`), linked to Route 35 below and Violet City to the east (Violet's west edge is opened at rows 21–24), the National Park gate and the Ruins of Alph gate. The Ruins gate is open and is the Ruins' north entrance: a gate front now stands at the top of the Ruins (door (8,5), `NORTH_GATE` in `tools/gen/ruins.py`).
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
- Deferred: the Suicune sighting; no fruit tree (no berry trees yet).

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
- **VS Seeker:** a Pokémon Center aide gives it, and every Johto trainer built so far (Routes 29–34) has Kanto-style rematch teams. Rematch tiers 2–4 unlock at Johto badges 4, 6 and 8; tier 5 waits for the Johto League. Check it with `tools/scenarios/goldenrod-vs-seeker.txt`.

**Closed or placeholder:**
- Radio Tower, the Underground (both huts) and the Magnet Train station are locked doors with sign text. The Radio Tower uses Celadon's condo style, and no Magnet Train rails are drawn.
- Bill is away from his family's house until Ecruteak.
- The Flower Shop lends the SQUIRTBOTTLE (see Route 36); Floria comes and goes as in Crystal.
- Whitney's battle portrait is TRAINER_PIC_LASS. Her overworld sprite (OBJ_EVENT_GFX_WHITNEY) is drawn.
- The map sections GOLDENROD_CITY and ROUTE_35 live in `src/data/region_map/region_map_sections.json`. The `.h` files are generated and git-ignored.
- Events were written by the untracked `.tbd/goldenrod_city.py` and `.tbd/goldenrod_interiors.py`; the committed files are the source of truth (ADR 0005).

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

- The Celebi shrine is read-only. The GS Ball event, Kurt and the Lass in the forest, and the gate teacher's "forest is restless" scene wait for the post-game.
- The Route 34 gate's Butterfree uses OBJ_EVENT_GFX_CLEFAIRY. (The project owner dislikes placeholder Pokémon sprites: Farfetch'd got its own on 2026-12-02.)
- There is no fishing yet: `tools/tbd.py encounters` cannot write fishing tables, and Crystal's pond has one.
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

## Ruins of Alph (parked on 2026-12-02)

- **Done and checked headless:** the Kabuto puzzle (solve, the "ESCAPE" message, tremors, holes, the fall into the Inner Chamber, FLAG_SOLVED_KABUTO_PUZZLE), wild Unown limited to A–K at level 12, and Research Center Scientist 1's "appeared" line. `tools/tbd.py check ruins` replays it all from a fresh Violet City game.
- **To do:**
  - the Omanyte, Aerodactyl and Ho-Oh puzzles;
  - the four wall openings (Escape Rope, Water Stone, Flash, Ho-Oh in front) and the item and word rooms;
  - the scientists' "all four solved" lines;
  - whether a hole draws under the player's own tile.
- Extend `check ruins` as each puzzle is finished.
- The Ruins have not been play-tested by the project owner yet.

## The Theft and the PC

- The Sealed boxes are done (game commit 0a1cb180a). Boxes below `stolen.sealedBoxCount` are hidden while FLAG_LOCKOUT_ACTIVE is set, so the Reclamation only has to clear that flag for them to come back.
- The PC is switched off only if every box was sealed.
- The Reclamation's design is ADR 0006.

## Still open, everywhere

- Johto badges are not shown on the trainer card.
- Some battle portraits are placeholders.
- The Mystery Egg.
- Route 46's trainer levels must rise to Clair's range when Blackthorn is built (ADR 0004).
- Day and night, planned for version 2.
