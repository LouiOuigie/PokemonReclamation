# Johto: what is built, what is a placeholder, what waits

A living list, newest areas first. Update it in the same change that builds, replaces or defers something. Decisions that are hard to reverse go in `docs/adr/` instead.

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

## Route 35 (built 2026-12-04)

**Scope chosen by the project owner:**
- The whole route, the Goldenrod gate (now open) and the National Park gate. The Park and the Bug-Catching Contest are the next area.
- Crystal's nine trainers at +8 levels (Whitney's range), each with VS Seeker rematches; Bug Catcher Arnie, Crystal's phone-rematch trainer, gets Crystal's later teams. Officer Dirk battles at any time.
- Randy's errand: he gives KENYA, a level 18 Spearow (`src/kenya.c`, OT RANDY, no real mail: the letter is only in the text). The sleepy man on Route 31 takes Kenya and gives TM50; Randy then gives an HP UP. Gen 3's TM50 is Overheat and the Route 35 TM is TM04 Calm Mind (the same-number rule). Check it all with `tools/scenarios/route35.txt`.
- Wild grass and pond tables (+8), Headbutt trees (Route +8).

**Closed or placeholder:**
- The National Park gate's officer turns the player back (VAR_TEMP_1 trigger at (5,2)).
- A guard at the top of the route turns the player back from Route 36 (trigger at (19,1)); remove him and add the north connection when Route 36 is built.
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
- The Flower Shop has no Squirtbottle until Route 36 is built.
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
- **Also done:** Route 35 (Route +8).
- **To add as maps are built:** Routes 36–39 (Route), 42 (Town), 43 and the Lake of Rage (Lake), 44–45 (Canyon).

## Ruins of Alph (parked on 2026-12-02)

- **Done and checked headless:** the Kabuto puzzle (solve, the "ESCAPE" message, tremors, holes, the fall into the Inner Chamber, FLAG_SOLVED_KABUTO_PUZZLE), wild Unown limited to A–K at level 12, and Research Center Scientist 1's "appeared" line. `tools/tbd.py check ruins` replays it all from a fresh Violet City game.
- **To do:**
  - the Omanyte, Aerodactyl and Ho-Oh puzzles;
  - the four wall openings (Escape Rope, Water Stone, Flash, Ho-Oh in front) and the item and word rooms;
  - the scientists' "all four solved" lines;
  - whether a hole draws under the player's own tile.
- Extend `check ruins` as each puzzle is finished.
- Neither the Ruins nor Union Cave has been play-tested by the project owner yet.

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
