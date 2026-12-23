# Parallel pilot, 2026-12-22 (#77)

Game and tools: main at `6d1c11ca`. Three players started together at 23:40 UTC. The supervisor read their logs and saves; players saw only their brief and assignment.

| Session | Start | Result | Losses | Play time | Calls |
|---|---|---|---|---|---|
| `tide` | League, supplied party and bag, no shopping | Beat Will on attempt 3 | 2 | about 4 min | 55 (72 s in the emulator) |
| `ember` | Same save, shopping allowed | Beat Will on attempt 2 | 1 | about 4 min | 70 (74 s in the emulator) |
| `fern` | Oak's Summons, blind | Stopped by Louie on the Vermilion pier, before a new badge | 0 | about 6 min | 106 (33 s in the emulator) |

## Second set

At 23:46 UTC Louie asked for a different player model, so three fresh players started at 23:48 from the same saves. Keep the two sets apart: the players' model and the way into the battle both changed.

| Session | Start | Result | Losses | Play time |
|---|---|---|---|---|
| `reef` | Same save as `tide`, no shopping | Beat Will on attempt 1 | 0 | about 2 min |
| `cinder` | Same save, told to shop before its first attempt | Beat Will on attempt 1 | 0 | about 2 min |
| `wren` | Oak's Summons, blind: buttons and screenshots only | Stopped on Route 30, see below | 2 | 22 min |

- `cinder` bought 10 Revives and 8 Full Heals (19800) and used 1 Full Heal and 1 Hyper Potion. The starting bag already held both kinds, so the purchases did not decide this win.
- `reef` used 1 Awakening, 1 Hyper Potion and 2 Full Restores. Three of its five fainted.
- **Tool fault, seen twice:** in battle, `use` with a sleep cure says "would have no effect: nothing used", but the item is spent and the sleep is cured (`cinder/commands.log`, 23:49:39; `reef/commands.log`, 23:49:27).
- **Hint given to `reef` and `cinder`:** enter the battle with `wait battle-menu 1500` instead of `mash A`.

### On through the League

`reef` and `cinder` carried on from their own saves until their first loss. Both beat all four of the Elite Four and lost to Champion Silver.

| Session | Revives after Will | Money spent | Lost to | Silver's Pokemon beaten | Healing items left |
|---|---|---|---|---|---|
| `reef` (never shopped) | 8 | 0 | Silver, first try | 1 (Sneasel) | 2 Full Restores |
| `cinder` (shopped before Will) | 18 | 19800 | Silver, first try | 4 (Sneasel, Gengar, Swampert, Magneton); Crobat at 12/48 of its bar | 1 Super Potion, 2 Potions |

- Seen: Silver's Swampert (level 63) beat all five of `reef`'s Pokemon. `cinder` needed two long stints with Poliwrath, and Silver healed Swampert once with a Full Restore.
- Levels at the end: 56 to 60 (`reef`), 56 to 61 (`cinder`). Silver's seen: Sneasel 59, Crobat 60, Gengar 61, Magneton 61, Swampert 63.
- Concluded: the supplied team has no move that hits Swampert hard. It is a preset team, so this says little about a team a player builds.
- One run each: the extra Revives went with a deeper run, but this does not prove they caused it.
- **Tool gaps:** the move-learning prompt suggests `learn MOVE`, which the players' control script did not allow (the supervisor's omission). `use` does nothing while the game asks whether to change POKeMON.

### Preparing and trying again

`cinder` knew Silver's team, prepared its own way for about 3 minutes and had two more League attempts. It lost to Karen both times and never reached Silver again.

- Prepared: taught Piloswine Ice Beam, sold 20 balls, bought 8 Revives, 15 Lemonades and 2 Full Restores (16280 down to 30). Before the second attempt: 4 Revives and 1 Full Restore.
- Seen: attempt 1 ended at Umbreon, attempt 2 at Murkrow with Gengar left. It finished with 2 Revives and 1 Full Restore unused, and says one switch command went wrong in attempt 2.
- Concluded: the supplied bag carried the first run. Once it is spent, this team's money does not replace it.
- **Tool faults, seen in the log, not reproduced:** `hold ORAN_BERRY POLIWRATH` said "no ORAN_BERRY in the bag" while `bag` listed one; `teach` left the teaching screens open when the Pokemon could not learn the move.

### Blind from the Summons

| Session | Result | Losses | Play time | Calls |
|---|---|---|---|---|
| `wren` | Stopped, out of ideas, on Route 30 before Mr. Pokemon's house: Cyndaquil Lv11 | 2 (Gold in the lab; a wild Pidgey) | 22 min | 452 (241 s in the emulator) |
| `moss` | Same start, told to play as a collector. Stopped, out of ideas, on Route 30: Cyndaquil Lv9 and five catches | 0 | 23 min | 670 (271 s) |
| `pine` | From `moss`'s save in Cherrygrove, told only what Elm asks. Reached Mr. Pokemon's house | 0 | 2 min | 44 (16 s) |
| `cove` | Same start as `pine`. Did not find the house in its 10 minutes | 1 (a youngster's Rattata) | 9 min | 173 (84 s) |

- Seen: at the sign "MR. POKeMON'S HOUSE STRAIGHT AHEAD!" `wren` took the left-hand fork, which leads behind a line of trees and on to Route 31. The supervisor walked a copy up the right-hand path to the door, so the way is open (`wren/supervisor-check/`).
- Seen in its notes: it also lost time finding the Vermilion pier entrance, on Route 29's one-way ledges, and at Cherrygrove's exit to Route 30.
- Seen: without help, `wren`, `moss` and `cove` all missed the house and ended up near Route 31 or Dark Cave; `pine` found it. All three who missed it describe a mailbox in a clearing behind a line of trees. `wren` and `cove` read the sign and still went left; `moss` does not mention it.
- Seen in their notes: `wren`, `pine` and `cove` each checked the berry house first, because nothing outside says whose it is. `wren` and `moss` lost minutes on Route 29's ledges.
- Concluded: a signposting problem, not a blocked map. `pine` and `cove` share `moss`'s save, so these are four players but only two separate journeys to Route 30.
- **Hint given:** after it stopped, `wren` was told to take the right-hand path at that sign. `wren/end/` is its save from before the hint. Everything later is assisted.

### After the hint

`wren` (assisted) reached Mr. Pokemon's house about a minute after the fork, delivered the egg, beat the red-haired rival and earned the Zephyr Badge from Falkner on its second try: Quilava Lv15, 17 more minutes, 1 more loss. It wrote that the hint alone was enough, and wanted a sign to Violet City on Route 31.

## First set, notes

**Seen in the logs and saves**

- `ember` bought nothing (18620 left = 20000 - 7080 for the loss + 5700 for the win). Both players had the same conditions, so this pair does not measure shopping.
- `tide` used 1 Full Restore, `ember` 6. Neither used a Revive.
- `ember` won with one Pokemon standing out of five, `tide` with four.
- Both let `mash A` run past Will's introduction into the battle, so it chose the first moves. `text` stopped there with "a menu or scene opened".
- `use FULL_RESTORE Typhlosion` failed once for `ember`: "no party screen opened" (`ember/commands.log`, line 840). Not reproduced yet.

- `fern` followed Oak's clue from the lab to the Vermilion pier, by flying. Its notes say Oak will battle before boarding; it was stopped before any such battle began.
- `fern` spent about 6 calls on button presses that seemed ignored after a wait or menu change, and about 6 finding Pallet Town's north exit (its own counts).

**Why it ended:** Louie stopped `fern` at 23:46 UTC and asked to wait for the player model he wanted. No further players were started.

**Help given:** none. `fern` ran the memory-reading `state` command once on Route 1, against its screen-only brief. It printed the map name, coordinates and party, so treat its choice to fly to Vermilion as not fully blind.

## Files

Each player has `commands.log` (every command, its output and seconds), `notes.md` (their own words, with the line naming their model left out) and one folder per checkpoint holding `session.json` and `state.ss`. The ROM is not included: rebuild it at `6d1c11ca` with `tools/reclamation.py rebuild-all summons league --no-release`, copy a checkpoint folder to `.reclamation/emu/NAME`, and run commands from the project root.

# The long Kanto journey, `river`

One save on `6d1c11ca`, from a new game. Blind until Mt. Moon; from there with the map and route-finder (Louie's choice), so assisted. From stage 3 a fresh player takes over at each stage with only the brief and `river/notes.md`.

| Stage | Result | Party | Active min | Losses | Save |
|---|---|---|---|---|---|
| 1, blind | Boulder Badge | Squirtle 14 | 17 | 0 | `river/end/` |
| 2, blind | Out of ideas in Mt. Moon | Wartortle 19, Spearow 6 | 21 | 0 | `river/end-2/` |
| 3, route-finder | Cascade Badge, Misty first try | Wartortle 22, Spearow 9 | 4 | 0 | `river/end-3/` |
| 4 | Thunder Badge from Lt. Surge, second try | Wartortle 29, Kadabra 19, Diglett 19, Spearow 10 | 16 | 2 (Gary on the S.S. Anne; Surge), each won on the next try | `river/end-4/` |
| 5 | Rainbow Badge from Erika, first try | Wartortle 33, Kadabra 25, Fearow 21, Diglett 20, Rattata 4, Pidgey 3 | 17 | 0 | `river/end-5/` |
| 6 | Rocket Hideout, Pokemon Tower, Snorlax caught; Soul Badge from Koga, second try | Blastoise 38, Kadabra 34, Snorlax 31, Fearow 26, Diglett 21, Rattata 4 | 20 | 1 (Koga) | `river/end-6/` |
| 7 | Safari Zone tried and left; Silph Co, Gary and Giovanni; Marsh Badge from Sabrina, first try | Blastoise 41, Kadabra 37, Snorlax 31, Fearow 26, Diglett 21, Rattata 4 | 12 | 0 | `river/end-7/` |
| 8 | Fly, Surf and Strength; Pokemon Mansion; Volcano Badge from Blaine, first try | Blastoise 44, Kadabra 37, Snorlax 31, Fearow 26, Diglett 21, Rattata 4 | 15 | 0 | `river/end-8/` |
| 9 | Earth Badge from Giovanni, first try: **all eight Kanto badges** | Blastoise 46, Kadabra 38, Snorlax 31, Fearow 27, Diglett 21, Rattata 4 | 4 | 0 | `river/end-9/` |
| 10 | Zapdos caught with the Master Ball; Victory Road; Kanto's League: first run beat all four and reached Gary's last Pokemon, then Lorelei once and Lance three times in a row (one of them entered with only Blastoise, at 2 HP) | Zapdos 61, Blastoise 54, Kadabra 38, Snorlax 32, Fearow 28, Diglett 21 | 36 | 5 | `river/end-10/` |
| 11 | Kanto's League again after only about 3 min of preparation: beat Lorelei and Bruno three times, lost to Agatha three times in a row (one of them without really trying, it says) | Zapdos 63, Blastoise 58, Kadabra 39, Snorlax 32, Fearow 28, Diglett 21 | 12 | 3 | `river/end-11/` |
| 12 | With the supervisor's advice: about 20 min of training on Trainers it had never met (Routes 12-15, 17, 18, 20), Kadabra to Alakazam, Snorlax 32 to 45, money 4,470 to 40,170; then **won Kanto's League on the first run**, with 9 Full Restores | Zapdos 65, Blastoise 59, Alakazam 46, Snorlax 45, Fearow 28, Diglett 21 | 26 | 0 | `river/end-12/` |

Paused after stage 6 from 03:43 to 04:15 UTC to keep the long journey near its 10% share; paused again after stage 7 from 04:27 to 05:48, because the account was thought to be near its usage limit; **`river` is Champion of Kanto after 18:31 on the game's clock, and is paused there** (Hall of Fame screen): full journeys had 18% of all play time against a target of 10%. Eight runs failed with two strong Pokemon; one succeeded with four and full supplies. The Summons is still far off: it needs the Elite Four rematch, which FireRed opens only after the Sevii Islands, and 80 species owned; `river` owns 15. The clock read 14:12 after stage 10 and 15:13 after stage 11. The game's clock read 10:15 after stage 8 and 10:32 after stage 9. Stage 9's battles were "mostly one Surf each": Blastoise is far ahead of its team. In stage 8 the way came mostly from memory of FireRed again; the locked Gym door and a townsperson's line about the Pokemon Mansion were the clues it did hear. In stage 7 nothing it heard pointed it to Saffron or Silph Co; it went from memory of FireRed. Dull: the Safari Zone's raised ground, where the route-finder also failed. Its notes give a route through the hideout's B2F arrow maze, which it called the dull part and solved mostly by trial and error; the route-finder cannot plan over arrow tiles.

The three Mt. Moon map layouts are identical to stock FireRed.

Stage 4 was cut off by the account's usage limit from 02:01 to 02:36 UTC and resumed from the same frame (`river/cut-4/`). From stage 5 the play tool is `tools/play.py` and `tools/reclamation.py` from `a12f8a3d`; the ROM and save are unchanged.

---

# Fourth wave, 2026-12-23 (running)

Chosen by the supervisor under Louie's standing instruction. Fresh runs use `a12f8a3d`; `river` and `wren` stay on `6d1c11ca`, where their saves load.

| Session | Start -> goal | Result so far |
|---|---|---|
| `juniper` | `icepath`, blind, same words as `sorrel` -> next new town | Out of ideas in Ice Path 1F after 13 min, 0 losses |
| `spruce` | Same | Out of ideas in Ice Path 1F after 14 min, 0 losses |
| `tide` | `blackthorn`, route-finder, must build its own six -> eighth badge | Rising Badge in 14 min, 1 loss to Clair, won the rematch: Ampharos 52, Poliwrath 50 (supplied), Golbat 49, Gligar 47, Swinub 47, Tangela 46 (caught). `tide/end/` |
| `tide`, second part | The same six -> the League | Beat Gold on the second try, then three losses in a row to Will, the first of the Elite Four, in 24 min; the last with one Pokemon left and Espeon at 34 of 48 bar units. Ampharos 57, Poliwrath 52, Piloswine 51, Golbat 51, Gligar 49, Tangela 47; money 0. `tide/end-3/`. Continued below |
| `tide`, third part | A planned experiment, a fresh player: its own preparation, then the League | **Won the Johto League on its sixth run**, beating Champion Silver (Sneasel 59, Magneton 61, Alakazam 61, Crobat 60, Gengar 61, Swampert 63). Lost to Karen twice, Andrew once and Silver twice on the way; beat Will all six times. Poliwrath 86, Golbat 66, Ursaring 64 (caught in Victory Road), Ampharos 64, Piloswine 62, Gligar 59; Poliwrath and Ampharos were supplied. The game's clock read 15:56, from Blackthorn. `tide/champion/` |
| `tide`, fourth part | Hall of Fame, a fresh player -> the Reclamation with the League team | **Beat Max on the first try**, 0 losses, no team changes; Ursaring, Ampharos and Poliwrath fainted. Saw the ending, went home, saw the credits, and stands in Pallet Town. About half an hour on the game's clock from Hall of Fame to home (15:56 to 16:28). `tide/end-5/`. Continued below |
| `tide`, fifth part | Pallet Town with its old team back, a fresh player: choose six, then follow the clues | Kept **four old and two new**: Blaze 80, Snorlax 72, Nidoking 69, Dragonite 67, with Poliwrath 93 and Ampharos 67. Beat all eight Kanto Leaders in the Masters League (one loss, to Misty), Lorelei twice, and lost twice to Bruno of the Kanto Elite Four, whose Machamp is 88. The game's clock went from 16:28 to 20:28. Stopped by its own choice. `tide/end-6/` |
| `wren` | Hive Badge save, now with the route-finder and a fresh player -> next badge | Three losses in a row to Whitney in 18 min, the last with her Miltank at about half HP. Quilava 26, Weepinbell 22, Drowzee 19, Makuhita 18 (traded in the Department Store), Togepi 5. `wren/end-6/`. Continues with its own plan, at most three more tries |
| `wren`, second part | Trained in the Goldenrod Underground, Route 35 and National Park, 15 Super Potions -> Whitney | Three more losses in 10 min; her Miltank survived the first with 1 of 48 bar units. Quilava 27, Makuhita 23, Weepinbell 22, Drowzee 19, Togepi 5; money 0. `wren/end-8/`. Now allowed up to 25 min to train or change its team |
| `wren`, third part | Up to 25 min to train or change its team -> Whitney, then the next badge | Trained for 2 min, Makuhita evolved at 24, beat Whitney on the first new try; Fog Badge from Morty on the second try. 13 min. Hariyama 31, Quilava 30, Sudowoodo 28, Weepinbell 22, Drowzee 20, Togepi 5. `wren/end-9/`. Continues |
| `wren`, fourth part | Fog Badge save, a fresh player -> next badge | Storm Badge in 11 min, Chuck on the first try, with a team below his level: Hariyama 35, Quilava 33, Sudowoodo 28, Hypno 26, Weepinbell 23, Togepi 5. One wipe to wild Tentacool and Tentacruel while training on Route 41. `wren/end-10/`. Continues |
| `wren`, fifth part | Storm Badge save, a fresh player -> next badge | Mineral Badge in 11 min: Gold at the Lighthouse, the medicine errand, Jasmine on the first try with only Quilava left standing, all Hyper Potions and 3 Revives used. Hariyama 37, Quilava 35, Hypno 32, Sudowoodo 29, Weepinbell 24, Togepi 5. `wren/end-11/`. Continues |
| `wren`, sixth part | Mineral Badge save, a fresh player -> next badge | Glacier Badge in 12 min, 0 losses: Lake of Rage, the red Gyarados caught with the last Great Ball, the Rocket base, Pryce on the first try. Gyarados 42, Hariyama 40, Typhlosion 37, Hypno 37, Sudowoodo 29, Weepinbell 25. `wren/end-12/`. Continues to the Radio Tower |
| `wren`, seventh part | Glacier Badge save, a fresh player -> next badge | Radio Tower: the shutters opened at once (order remembered from the older games), Director rescued, one loss to Silver, then three in a row to the last Rocket executive (Golbat 45, Nidoking 46, Muk 45, Mightyena 46, Houndoom 48) in 15 min; the third left only Houndoom. Hariyama 43, Gyarados 43, Hypno 40, Typhlosion 38, Weepinbell 36, Sudowoodo 30. `wren/end-13/`. Continues as a planned experiment: up to 25 min of its own preparation, at most three more losses to that executive |
| `wren`, eighth part | The same save, a fresh player -> eighth badge | Beat the last Rocket executive on the first try after shopping only, by leading with Hypno; Tin Tower, Ice Path, Clair on the first try with only Hariyama standing; **Rising Badge, 0 losses: all eight Johto badges.** Hariyama 46, Gyarados 44, Hypno 40, Weepinbell 39, Typhlosion 38, Sudowoodo 30. The game's clock read 12:57. `wren/end-14/`. Continues to the League |
| `wren`, ninth part | Rising Badge save, a fresh player -> the League | Caught Lugia with the Master Ball; lost once each to two Trainers on the way, beat Gold on the third try, then **three losses in a row to Will**, best try two of his five down. Lugia 51, Hariyama 49, Typhlosion 49, Gyarados 46, Hypno 42, Weepinbell 41; money 0. The game's clock went from 12:57 to 16:37. `wren/end-15/`. Continues as a planned experiment: up to 25 min of its own preparation, at most three more losses to Will |
| `wren`, tenth part | A planned experiment: its own preparation, then Will again | **Three more losses in a row to Will, six in all.** The first was close: his last Pokemon, Espeon, at 10 of 48 bar units before a Full Restore. Lugia 52, Hariyama 51, Hypno 50, Typhlosion 50, Gyarados 48, Weepinbell 41; money 0. The game's clock went from 16:37 to 18:46. `wren/end-16/`. Paused at Indigo Plateau until the League's levels are decided |
| `laurel` | Summons with Chikorita, route-finder, plays as a collector -> first new badge | Zephyr Badge in 15 min, second try: Pidgey 14, Geodude 12, Chikorita 10, Butterfree 10, Zubat 6, Spinarak 5. `laurel/end/` |
| `laurel`, second part | Zephyr Badge save, a fresh player -> next badge | Hive Badge in 12 min, second try against Bugsy: Pidgeotto 19, Bayleef 19, Geodude 16, Butterfree 14, Zubat 9, Egg. `laurel/end-3/` |
| `laurel`, third part | A fresh player, not told of `wren`'s losses -> next badge | Plain Badge in 10 min, second try against Whitney: Bayleef 23, Geodude 21, Pidgeotto 20, Butterfree 14, Zubat 11, Egg. `laurel/end-4/`. Continues |
| `laurel`, fourth part | A fresh player -> next badge | Fog Badge in 12 min, Morty on the first try with 3 Revives, 0 losses: Pidgeotto 26, Bayleef 26, Geodude 24, Zubat 16, Butterfree 15, Egg. `laurel/end-5/`. Continues |
| `laurel`, fifth part | A fresh player -> next badge | Mineral Badge in 17 min, before Chuck: one loss to Gold at the Lighthouse, one to Jasmine, each won on the second try. Gyarados 34, Meganium 34, Graveler 29, Pidgeotto 29, Zubat 16, Togepi 5. `laurel/end-6/`. Paused: fewer players while the account nears its usage limit |
| `laurel`, sixth part | Mineral Badge save, a fresh player -> next badge | Storm Badge from Chuck on the first try, 0 losses, in 4 min; a sailor in Olivine gave Strength for the Gym's boulders. Gyarados 35, Meganium 35, Pidgeotto 30, Graveler 29, Zubat 17, Togepi 5. Six Johto badges at 6:52 on the game's clock. `laurel/end-7/`. Continues |
| `laurel`, seventh part | Storm Badge save, a fresh player -> next badge | Glacier Badge from Pryce on the first try, 0 losses, in 13 min; caught Flaaffy (now Ampharos) and the red Gyarados. Ampharos 38, Meganium 38, Gyarados 37, Pidgeotto 32, Graveler 31, Zubat 18. Seven Johto badges at 7:57 on the game's clock. `laurel/end-8/`. Continues to the Radio Tower |
| `laurel`, eighth part | Glacier Badge save, a fresh player -> next badge | Freed the Radio Tower (switch order from memory; one loss to Silver, one to Max, both won on the second try), then **stuck at Ice Path's boulders** and stopped, out of ideas, after 24 min. Ampharos 42, Gyarados 40, Meganium 39, Graveler 35, Pidgeotto 33, Golbat 26. 9:47 on the game's clock. `laurel/end-9/`. Continues with a hint from the supervisor (below) |
| `laurel`, ninth part | Mahogany save, a fresh player with the boulder hint -> next badge | **Through Ice Path with the hint**; caught Swinub; then **three losses in a row to Clair** (50-53), the last with four of her five down and 23 Hyper Potions used. Swinub 47, Ampharos 44, Gyarados 41, Meganium 39, Graveler 36, Pidgeotto 33. 10:56 on the game's clock. `laurel/end-10/`. Continues as a planned experiment: up to 25 min of its own preparation, at most three more losses to Clair |
| `laurel`, tenth part | Blackthorn after three losses, a fresh player -> Rising Badge | **All eight Johto badges.** Beat Clair on the sixth try overall (two more losses, then a close win), after about 14 min of preparation in three rounds; one loss to Camper Quentin. Swinub became Piloswine; Ampharos's Thunder Wave and Light Screen were the key to Milotic. Piloswine 48, Gyarados 46, Ampharos 45, Meganium 43, Graveler 37, Pidgeotto 34. 13:09 on the game's clock. `laurel/end-11/`. Continues to the Johto League |
| `laurel`, eleventh part | Rising Badge save, a fresh player (resumed once after the usage limit) -> Johto League | **Did not reach the League: three losses in a row to Gold** near the top of Victory Road (54-57, two Full Restores). Lost once each to Psychic Richard and Cooltrainer Marcus, then beat them. Went back to Ice Path for Waterfall; caught Suicune at the Tin Tower with the Master Ball. Suicune 51, Gyarados 50, Piloswine 49, Ampharos 49, Meganium 45, Pidgeot 36. Money 0. 15:55 on the game's clock. `laurel/end-12/`. Continues as a planned experiment: up to 35 min of training, at most three more losses to Gold |
| `laurel`, twelfth part | Three losses to Gold, a fresh player with its own preparation -> the League | **Beat Gold on the first try, then lost three times in a row to Will.** 17 min of preparation (last unfought Trainers, wild Pokemon in Victory Road, Suicune taught Rain Dance's use with Surf); each loss to Will went to his third, fifth and fourth Pokemon. Suicune 62, Gyarados 61, Ampharos 57, Meganium 51, Piloswine 49, Pidgeot 37; money 0. 22:09 on the game's clock. `laurel/end-13/` |
| `alder` | Ice Path from its second floor (`juniper`'s save, walked down by the route-finder), blind | Out of ideas on the boulder floors after 18 min, 0 losses. `alder/end/` |
| `poplar` | `icepath`, blind, same words plus one line of route advice | Out of ideas on Ice Path 1F after 21 min, 0 losses. Followed the advice across the big sheet by about 14 min, then stuck on a second patch of ice. `poplar/end/` |
| `sedge` | `blackthorn` on `23c45f4f`, route-finder, must build its own six around status moves and defence, at most one of the five supplied -> eighth badge, then the League | Rising Badge in 14 min, 0 losses: Ampharos 51 (supplied), Lickitung 48, Gligar 47, Golbat 46, Tangela 46, Wobbuffet 45. Wobbuffet's Mirror Coat beat Clair's Dragonair and Kingdra. `sedge/end/`. Continued below |
| `sedge`, second part | The same six, a fresh player -> the League | Beat Gold on the second try, then Will twice in six challenges (four losses to Will, two to Dori, one of them a forfeit); 33 min. It stopped by its own choice, with 27 min and about half its training time left: no money, and it saw no realistic way through. Wobbuffet 59, Ampharos 55, Lickitung 49, Golbat 48, Gligar 47, Tangela 46. `sedge/end-2/` |
| `osier` | `icepath` on `23c45f4f`, blind, given the new Ice Path entry from `docs/player/faq.md` | Out of ideas on Ice Path 1F after 17 min, 0 losses. Reached the big sheet at about 13 min and left it on the east side, then could not find the gap. `osier/end/` |
| `linden` | `reclamation` on `23c45f4f`, blind, only Typhlosion 64, Sudowoodo 58 and Noctowl 57: the half of the party `maple` left out. Told from the start that items may be used and to read each message -> the ending | First try, 6 min: all three fainted to Max's first Pokemon, Lapras 70, with 9 Hyper Potions and 5 Revives unused; it skipped some messages. Put back to the start as `maple` was, at most two more tries. `linden/loss-1/` |
| `linden`, second try | Same three, at most two more tries | Lost again to Lapras alone in 9 min, with 10 Hyper Potions, 4 Full Restores and 5 Revives used; Max healed Lapras once from the red. `linden/loss-2/`. For its last try the rule is lifted and all six may fight, to tell a bad trio from a weak player |
| `linden`, last try | Same start and player, all six allowed | Beat Max in 13 min with 2 Revives and no potions, only Piloswine down; saw the whole ending. `linden/end-3/` |
| `yarrow` | `radiotower` on `23c45f4f`, blind, the same words as `cedar` | Rescued the real Director and got the Keycard in 26 min, 0 losses; stopped with too little of its 30 min left to climb the tower again. Not told of `cedar`'s trouble. `yarrow/end/` |
| `cedar` | `radiotower`, blind -> settle the trouble in Goldenrod | Found the false Director, the Basement Key and the warehouse, beat Silver; out of ideas at the shutter switches after 24 min, 0 losses. `cedar/end/` |
| `briar` | Branch of `wren` in Goldenrod Gym before any battle there (rebuilt by replaying its inputs, `briar/start/`), route-finder, not told of `wren`'s losses -> beat the leader | Plain Badge in 12 min, second try. Traded an Abra for Makuhita (21), hatched the Egg; Quilava 25, Weepinbell 22, Drowzee 19, Togepi 15. One other loss, to Juggler Irwin on Route 35. `briar/end/` |
| `aspen` | Summons, collector | Stopped after 2 min: the play tool chose Cyndaquil for it (`tool-faults/text-first-question/`). Replaced by `laurel` |

- **Three of three blind players have stopped on Ice Path's first floor**, after 12, 13 and 14 minutes. The supervisor's route-finder reached the B1F ladder from where `sorrel` and `juniper` stopped, so they were not trapped (`spruce` not tested). A rough model of the floor needs about 12 slides from `juniper`'s spot.
- **`alder` worked out the idea but not the solution.** After about 5 min it concluded that B1F's boulders must drop through the holes to stop your slides on the ice below. It then could not get a boulder to a hole through the rocks. It wanted a line linking boulders to holes, a hint which goes where, and rocks that look less like floor. It fell through a hole by surprise, and nothing trapped it.
- `juniper` and `spruce` both say part of the trouble was their own play: several tiles per move, from still screenshots.
- All three wanted someone in Mahogany to say where to go next. `juniper` was also misled by "Are you off to see the GYARADOS rampage at the LAKE?", which is said at any point in the story: `MahoganyTown_EventScript_Gramps` checks nothing.
- Elm offers to heal and does not: `game-faults/elm-does-not-heal/`, found by `laurel`.
- **Whitney (Clefairy 22, Teddiursa 23, Miltank 24) is hard but fair on this evidence; no change recommended.** `wren` lost six times, then trained for 2 min, evolved Makuhita into Hariyama and won. `laurel` lost once, trained briefly on Route 34 and won with Bayleef's poison and a level 21 Geodude, which resists Stomp and Rollout. In December a level 29 Graveler beat her without trouble. Both players named Attract on a mostly male team and Rollout as the causes. `briar`, playing `wren`'s save from before the Gym and not told of its losses, won on its second try with Makuhita only at 21, using Sand Attack, sleep, Super Potions and Revives.
- **The shutter puzzle under Goldenrod can be solved, from the start and from `cedar`'s position.** By the game's own table (`cedar/supervisor-check/shutters.log`), of the six ways to turn on three switches only 3, 2, 1 opens the way, and a beaten Rocket's hint, "the switch on the end is the one to press first", points to it. From `cedar`'s position the supervisor turned switch 1 off and on, beat the trainers on the way and walked into the warehouse. `cedar` reports having tried 3, 2, 1; whether all three were off first is not known. It wanted text saying which shutter moved, because most are off screen.
- **`yarrow` solved the shutters blind in about 3 min, with the game's own hints.** It first turned on 2, 1, 3, found no way on, heard the second Rocket, turned all off and used 3, 2, 1. It was unsure which end "the switch on the end" meant, and like `cedar` it could not see what a switch moved. One of two blind players through; no change recommended.
- **Finding the Underground:** `yarrow` found the entrance by trying doors, `cedar` by its sign. Both hesitated at the tower's staircases over which side to step on from.
- **The sea between Olivine and Cianwood is too busy for both players, and the numbers agree.** `wren` (two stages) and `laurel` each called it dull: wild Tentacool and Tentacruel keep appearing and block running. One wipe.
  - Seen in `game/src/data/wild_encounters.json`: the sea at Olivine, Routes 40 and 41 and Cianwood has rate 13, FireRed's own sea routes (19-21) have 2. By `DoWildEncounterRateTest` that is about 13 fights per 100 tiles against 2, before the small rise the game adds between fights.
  - **Decided by Louie, 23 December: halve the sea's encounters.** Target: Crystal's own 6 per 100 steps on the ten sea maps now at 13. Louie then added Johto's inland water (8 to 4, 4 to 2, Lake of Rage 13 to 6), so all of Johto's surf water uses Crystal's own rate. Done in `43dd44eb9`. Checked: every Johto surf rate went 13 to 6, 8 to 4 or 4 to 2 (78 entries, 39 for each version of the game), and nothing else in `wild_encounters.json` changed. 
  - **`skerry` crossed the calmer sea both ways** (blind, `43dd44eb9`, Route 40 start) and brought Jasmine the medicine in 20 min, 0:59 on the game's clock, no losses. Two wild fights going out, five coming back. Out: "about right", and it would cross again for fun. Back: "too busy", mostly because it was lost on Route 41 among rock walls that look alike (`skerry/shots/skerry-80810.png`). It wanted a landmark or a swimmer pointing to Olivine. One player; no further change recommended.
  - The Lighthouse's ladders sent it back and forth between the same floors, as others found.
  - Its "Can't escape!" is the game's ordinary message when running fails (`battle_message.c`), not a trap. Land and fishing do not change.
  - Why: `water_mons` in `tools/reclamation.py` multiplies Crystal's percentage by 2.1. Crystal's own figure is 6 per 100 tiles. Eleven maps have 13, ten have 8.
  - Also a cause of failed escapes, not checked further: both players' leads were below or near the wild level of 34.
  - Suggested: use Crystal's percentage as it is (13 becomes 6). For Louie to decide.
- **From Olivine to the seventh badge the game's own clues were enough** for `wren`: people in Olivine, Mahogany and at the lake, then Lance, then the passwords from Rockets. It says the route itself came from what people said.
- **Bug, reproduced on `22e8195b0`, fixed in `8f0fb8437` and rechecked: Suicune in the Tin Tower could be lost for good.** On the fixed build the battle starts again both after running and after losing (`wren/suicune-check/fix-check.log`). Before the fix: Lose to it or run, and once you leave the tower it can never be fought again.
  - Expected: `TinTower_1F/scripts.inc` says "Run from, SUICUNE stays to be battled again".
  - Seen: right after running, A at (9,11) starts the battle. After leaving and coming back, Suicune stands at (9,9), behind solid tiles, and A at (9,11) does nothing. After losing it is the same on the first return.
  - Cause, from the code: `setobjectxyperm 9, 10` lasts only until the map is loaded again, then Suicune's own position (9,9) returns. After a loss that line never runs.
  - Evidence: `wren/suicune-check/` (`run-away.log`, `lose.log`, `after-losing.png`). `wren` met it by itself after running.
- **Ice Path's boulders: one player through, one stuck.** `laurel` thought one boulder, in the hole at (5,8), was enough, and could not find a way to push one there.
  - `wren`'s log: with three boulders down it could not reach the ladder; with all four it could. Each went to the hole nearest to it: (9,10) to (6,13), (8,9) to (5,8), (12,8) to (12,3), (18,8) to (13,14).
  - The FAQ (`667f6c067`) says what boulders are for, not that all four are needed. **Intervention:** `laurel`'s next player is given the FAQ's text plus one line: "There are four boulders and four holes: each boulder goes into the hole nearest to it, and you need all four."
  - **The hint worked:** "clear, and enough to know what to do". It left out how to push them; two needed long routes, which `laurel` worked out and called fun.
  - `laurel` also saw boulders go back when it walked far enough away on the same floor. The FAQ names only leaving the floor.
  - Suggested for the FAQ: the line above, and "walk far away or leave the floor and it goes back".
  - This does not reopen Louie's decision to leave the map as it is; it is about the hint.
- **`wren` is the first player through Ice Path**, with the route-finder, in about 7 player minutes. It called the four boulders "the most satisfying puzzle of the run" and the wild battles there an interruption.
- **The team raised through all of Johto reaches the League at levels 30-46**, against Will's 54-57. The route-finder's running from wild Pokemon lowers this.
- **`wren` is behind the level curve by now**, by about 2 to 18 levels per Pokemon against the last executive. Part of that may be the test: the route-finder's `travel` runs from wild Pokemon, so an assisted player gains less experience than someone walking. Not measured.
- **The Rocket base under Mahogany is dull for the same reason to both Johto players:** its floor traps and camera alarms keep starting similar fights. `wren` also disliked walking between floors to find the right stairs. Both got through without a loss, and both understood Lance and the passwords.
  - **`badger` (blind, `43dd44eb9`) got stuck there after 14 min**, no losses. Exciting: Lance's entrance. Then "repetitive": alarms bring two weak battles at a time, floor traps interrupt walking. It understood that the boss knows the password, but not where to look.
  - Checked: the way on is a gap four tiles wide in the wall along the bottom of the second floor's corridor, near its east end, round to the next warp tile. It is in plain sight; `wren` and `laurel` passed it with the route-finder. The map is fine; the FAQ has nothing on this hideout. **Intervention:** `badger`'s next player is told about the gap. `badger/end/`.
  - Three of three players now call the traps and alarms dull. Possible later change, not for this release: one Grunt for each alarm.
  - **`badger`'s next player settled the hideout, clock 15 -> 34, no losses** (1:35 on the game's clock), with the one hint about the gap. Good: the research note about stolen Pokemon and their original trainer ("the best hook"), the rival's doubts, two passwords opening the boss's door ("very satisfying"), Murkrow's password, the ambush with Lance. Dull: walking back and forth on the research floor. It ended with one of four Pokemon standing, after three Electrode. Idea for later: the corridor door could say it takes a different password. `badger/end-2/`.
- **The Masters League's Elite Four: `otter` stopped after three losses in a row to Agatha** (prepared team at 85, with the route-finder; 2:40 on the game's clock; `61ea357f5`). Lorelei 5-0, Bruno 3-2, Agatha 0-3; Lance not reached.
  - Agatha's Mewtwo, level 90, with Calm Mind and up to two Full Restores, is the wall. The last try got it to 18 of 48 bar units. `otter` called it "the best part": paralysis, Light Screen and Snorlax from the box "felt like a real plan".
  - Dull: Lorelei and Bruno again before each try. A loss costs about 9,000-10,000, so "losing also made the next try weaker"; it sold 40 Ultra Balls to go on. A prepared start has little money, so this may be milder in a real game.
  - B does not close "Which ELITE FOUR will you face?". Checked: the script asks for that on purpose, and the choice only sets where the door leads. `otter/end/`.
  - **`otter`'s next player lost three times in a row to Bruno** (clock 22 -> 34; 3:38 on the game's clock). It prepared for only 4 of its 30 min, trained nothing, and could buy 2 Revives and 1 Full Restore. Lorelei 3-0, Bruno 0-3; the last try ended at his sixth and last Pokemon, Machamp, under half. Now at money 0, and paused. `otter/end-2/`.
  - A loss takes 120 x the highest level with eight badges (10,560 at level 88), as in FireRed, or all the player has. So at money under that, each loss empties the purse and the next try has no supplies.
  - **What this does and does not show:** a prepared team at 85-88 with a prepared start's 50,000 did not get past Agatha in two parts. It does not show that the Masters League is too hard for a player who earned money and chose a team on the way to it.
- **Seventh wave, from 15:00 UTC, blind, on `126e74a45`:** `hyssop` goes on from Violet City with its own Chikorita team, with training allowed, and `heath`, who beat Blaine on an older build, rests from Misty and looks up the Leaders it has beaten (Mew's story is new on this build; it is not told). Both saves were moved by saving in the game; place, party, money and the beaten Leaders were checked. Only two players: the account is near its usage limit until 17:30 UTC.
- **Sixth wave, from 12:25 UTC, all blind:** `heath` (Masters League), `tansy` (Morty and on to Olivine) and `bramble` (Mahogany) go on with fresh players on their own builds, where their saves load; `aster` (Violet City) is new, on `5b58ebea9`. Added since: `clover` (Johto League), and on `9d16f6282` `cypress` (the Reclamation without Typhlosion) and `myrtle` (the National Park's contest), `yew` (the Ruins of Alph, where the release notes' draft says only one of four puzzles works), `ginger` (Sprout Tower, which `aster` gave up), `teasel` (the Reclamation with `sorbus`'s four), and on `c5bd8d742` `hyssop` (the Summons to the first badge with Chikorita: until now only assisted `laurel` had begun with Grass). On `ecab1ebb8`: `mallow` (Blackthorn, Clair and the Dragon's Den, not played blind before).
- **Fifth wave, 10:09 to 11:14 UTC, all blind, on `39412083d` and `9089387ed`:** `thorn`, `willow`, `clover`, `bramble`, `fennel`, `tansy`. No crash, freeze or lost progress.
- **Ilex Forest, blind: `quince` went from Azalea to Goldenrod in 29 min, no losses** (1:00 on the game's clock; `61ea357f5`; Quilava 24, Pidgeotto 21, Flaaffy 20).
  - The goal was clear within 2 min. The herding took 15 min, 7 or 8 of them because of the fault below. It also saw no hint that the side you talk from decides where the bird runs: at the last spot, from the east it goes home, from the west it goes round again (as the script says). Suggested: one FAQ line, no change to the puzzle.
  - Good: the bird's reunion with its boss, Cut, then Erika at the shrine. It wanted a sign to the north gate (about 7 min round the pond). `quince/end/`.
- **Fault of the map, found by `quince`: in Ilex Forest treetops hide the Farfetch'd at two of its ten spots**, (26,37) and (12,37). Herding it is how the player gets Cut. `quince` lost about 7 min walking past it. Pictures of all ten spots: `game-faults/farfetchd-under-trees/`. **Fixed in `63413fce4`; rechecked, the bird is plain at all ten.**
- **Ecruteak's story, blind: `tansy` followed it to its end without the Gym in 21 min, no losses** (0:53 on the game's clock; `9089387ed`; Quilava 29, Pidgeotto 26, Flaaffy 26). It retold the two towers, the three beasts and the rainbow Pokemon correctly.
  - Exciting: Surf as the Dance Theater's gift, Silver in the maze, the floor giving way and the beasts, then the sage's legend, which "landed better because I'd already seen them". Dull: Flareon's Sand-Attack; about 3 min lost in the tower's maze.
  - Townspeople gave it every goal but one: it met Silver by chance. It could not find the east tower and wanted someone to say where it is or why it is closed.
  - Small: the Kimono Girls battle as "LADY", in a sun hat. `tansy/end/`.
- **Decided by Louie, 2026-12-23** (recorded in `9d16f6282`): the Tin Tower, the lighthouse and the Radio Tower show their floor on arrival; the caves keep their encounter rates; no hint is added in Olivine. Rechecked by the supervisor on that build: "RADIO TOWER 3F", "LIGHTHOUSE 4F", "TIN TOWER 5F" (`game-faults/floor-names/after-change.png`). Do not propose the other two again.
- **Masters League, blind: `heath` beat Blaine on the first try and lost to Misty three times in a row** (clock 19 -> 56; 3:12 on the game's clock in all; `61ea357f5`). Two of eight Leaders done. Ampharos 65, Typhlosion 64, Gyarados 62, Piloswine 60, Sudowoodo 58, Noctowl 57 against 66-70. No training, no team change; each time only one or two of Misty's Pokemon were left.
  - "Would I play on? Yes. Misty feels beatable, and I want to know what answered her." It told the Leaders apart easily by their lines, teams and Gyms.
  - The Hoenn guest before each Leader (Roxanne, Flannery, Wallace) was "a good surprise the first time. By the third, it is a pattern I expect."
  - It could heal between Wallace and Misty, but had not known that it could. It wanted a shop with Revives: Cerulean's sells none.
  - It never found the way to Celadon's Gym (a tree to CUT stands before it, as in FireRed; Typhlosion knows CUT). One loss came from pressing A too often: a rematch's YES is already chosen. Paused by the three-loss rule. `heath/end-2/`.
- **Morty to the lighthouse, blind: `tansy` won the Fog Badge on the second try and reached Jasmine** (clock 21 -> 56; 3:07 on the game's clock since Route 37; `e86f04621`). Typhlosion 37, Pidgeotto 26, Flaaffy 27. It stopped at Jasmine's errand because nobody in its team can learn Surf; a fresh player goes on without a hint.
  - The rematch was the best part. It lost first to Gengar's Hypnosis and Dream Eater. Mapping the Gym's invisible floor was "fun at first but tedious after repeated falls".
  - **The lighthouse was where it was most lost:** "I couldn't tell which one I was on after a ladder. A floor number or an arrival banner would fix that." Second player in a row to ask, after `fennel` in the Radio Tower.
  - It saw no hint of where to find a Pokemon that can learn Surf. There are some at hand (from the game's files): a house in Olivine gives the Good Rod, and Krabby bite there.
  - It suspected the HP bars of being drawn wrong. Checked in its picture: the bar shows a red sliver, as it should. `tansy/end-2/`.
- **`sage` beat Gold at last, and got lost in Union Cave** (third part, 34 min, clock 60 -> 95; 4:33 on the game's clock since the Summons; ROM of `5c9d96c64`; from the screen). Two more losses, five in a row to Gold in all; Chikorita was left with about 15%, then with about 2 HP. Won at 83, on the sixth try, when Pidgey had learned Gust and Totodile was Croconaw 18: "most satisfying fight so far", "the win felt earned".
  - Preparation took 13 minutes by its count; about 6 of them went on the PC. Dull: the walk between grass, Center and Gold after each loss; 60 in money after the first Trainer "bought nothing".
  - Goals: Gold's "people in black uniforms down south, the guys who robbed you" was "the strongest hook so far"; a sign, a guard and a hiker in the cave agreed with it.
  - **Union Cave is open:** the supervisor walked a copy from its last position to Route 33. From (11,6): south past the hiker, right, down the narrow corridor on the east side, then **west** at the wide place, down the long west side, and right along the bottom. The FAQ says only "through Union Cave".
  - **Not a fault: "the PC does not let me take Ledyba".** The supervisor withdrew it in a copy. The hand was one row too low; there it covers the Pokemon above, and only the small shadow shows the place. FireRed's own screen.
  - Croconaw 21, Pidgey 9, Caterpie 7, Hoppip 7 and the Egg. Rests now, to stay below the account's usage limit; goes on later on the fixed ROM. `sage/end-3/`.
- **The way down Olivine's Lighthouse: jump. `hyssop` stopped again, on a wrong hint** (12th part, 13 min, clock 289 -> 302; 13:34 on the game's clock; the fixed ROM of `a7c23bb97`; from the screen). No battle lost. Its first step worked, then "the hint doesn't fit": right, the supervisor's search had walked over a hole as if it were floor.
  - **Played by the supervisor from its last position:** a hole on the right side of each floor drops to the floor below, and the next hole is two steps further on. From Jasmine: right side of the 6th floor, hole at (16,5) or (17,5), then two steps down on every floor to the ground floor. 28 steps from Jasmine to the street (`supervisor-tools/lighthouse-way-down.py`).
  - An earlier player found and liked this ("dropping down the lighthouse's holes"); `hyssop`, two players in a row, took the holes for a mistake to avoid. Nobody in the tower mentions them. A line for the FAQ is suggested. `hyssop/end-12/`.
- **THE RECLAMATION IS WON BY THE TEAM RAISED FROM THE SUMMONS, and half of that team stays: `laurel` beat Max on the second try** (17th part, 10 min, clock 275 -> 285; 26:35 on the game's clock since the Summons; the fixed ROM of `a7c23bb97`; with the route-finder).
  - **The loss:** its own old Lapras 70 took out almost everyone. Healed on the spot, no money lost, only the items used up. Then Ampharos led with Light Screen and Thunder, "the turning point"; Suicune beat Nidoking and Dragonite, Meganium wore down Jolteon, Gyarados took Snorlax.
  - **Its new six: three old, three from Johto.** Charizard 74, Lapras 70, Snorlax 69; Gyarados 68, Ampharos 60, Meganium 54. It keeps Meganium as the starter that "kept turning up at the key moments", Gyarados as its sweeper and Ampharos as the one that beat Lapras. "Suicune is the hard one to leave." This is what the owner hoped for from Silver's level curve: a reason to keep some of the Johto team. One player, and it was asked which it would keep, so not proof.
  - "Fighting my own team, and seeing them hold back, was the best moment"; "'They never stopped being yours' landed well". It knew each next step from Lance, Oak and Gold.
  - Small: between the League and Max, Gold in the Indigo Center still says "Good luck..." as before the League (one fixed line in `IndigoPlateau_PokemonCenter_1F/scripts.inc`). Dull: sorting the PC.
  - Goes on after the story, free to choose. `laurel/end-17/`.
- **`river` finished the Sevii Islands quest: Sapphire at 298, given to Celio at 299**, four minutes after the warehouse's arrows were explained. 62 species.
- **Ice Path's boulders: the supervisor's first note failed `bramble`, the second is played through** (seventh part, 15 min, clock 188 -> 203; 9:18 on the game's clock; ROM of `5c9d96c64`; from the screen). No battle lost.
  - **The supervisor's mistake:** the search for the pushes started from a spot inside a wall, so the note had the boulders in an order that a player cannot start with. `bramble` was right: "I never found a way to stand on the east side of boulder 1". It also missed which ladder was meant, and STRENGTH.
  - **Corrected and tried in the emulator on the ROM of `a7c23bb97`:** all four boulders fall, 212 steps in all, without leaving the floor. Order: (9,10) right 1, down 3, up 1, left 5, down 1, right 1; (8,9) left 2, up 3, down 1, left 1, down 1; (18,8) right 1, down 5, left 3, down 1, left 3; (12,8) up 2, left 1, up 2, right 2, up 1, left 1. No repeated trips to the ladder needed.
  - **As a picture:** `ice-path-boulders/ice-path-boulders.png`, with walls darkened, as "rocks and floor look alike" came up again. `bramble`'s next player tries it, on the fixed ROM.
  - Dull: "constant wild Golbat, Swinub and Sneasel" between pushes. `bramble/end-7/`.
- **THE JOHTO LEAGUE IS WON BY A TEAM RAISED ALL THE WAY FROM THE SUMMONS: `laurel` is Champion** (16th part, 17 min, clock 258 -> 275; **26:07 on the game's clock since the Summons**; ROM of `5c9d96c64`; with the route-finder). It won in one run without a loss, after 9 minutes of preparation. The first team in this campaign that grew from Elm's starter to the Champion in one save.
  - Gyarados 68, Suicune 64, Ampharos 59, Ursaring 55, Meganium 54 (its starter), Piloswine 51: six Pokemon, all used. The Champion, Silver: Sneasel 59, Magneton 61, Gengar 61, Crobat 60, Alakazam 61, Blaziken 63.
  - **On the way:** three losses to Gold before the League, then six lost League runs: Will three times, Dori, Andrew and Karen. What changed most over the last two parts was knowledge, one move and healing items; the levels went from 50-63 to 51-68.
  - Money again: 23 rematches with Poke Fan Brandon, 10,600 -> 47,400, spent on 8 Revives and 11 Full Restores. About 1,600 each and 1,870 experience; "dull", and "may make money too easy". They take hardly any time on the clock.
  - Good: Karen and Silver, "close and needed real switching"; Silver's surprise team from Hoenn.
  - Afterwards it understood the next goal from Lance in the Pokemon Center: Max, under Mahogany's shop. Moved by an in-game save to the fixed ROM (`a7c23bb97`) and goes on to the Reclamation. `laurel/end-16/`.
- **The freeze before Gold's battle is fixed (`fc32a5fd4`), and the supervisor's replay agrees:** 9 of 9 start times begin the battle, 4 of them with the sailor frozen in mid-step. See `game-faults/gold-lighthouse-freeze/`.
- **`hyssop` beat Gold on the first try, met Jasmine, and could not find the way down the Lighthouse** (11th part, 24 min, clock 265 -> 289; 13:15 on the game's clock since the Summons; ROM of `5c9d96c64`; from the screen). One loss, to a sailor's Machop with a tired team and 12 unused Super Potions; won the rematch. Pidgeotto 34, Graveler 31, Bayleef 25.
  - It was not trapped, but the way that the supervisor first gave (by stairs alone) was wrong: its search did not know that a step on a hole drops the player. See the next part.
  - Good: Gold, "the best fight of the session"; finding Jasmine after the climb. Dull: the ladders look alike, going up and going down, and the trip must be made again with the medicine.
  - It opened CHEATS by mistake while reaching for SAVE and changed nothing; so did `bramble`. The entry is only in the debug builds that the players use.
  - Moved by an in-game save to the fixed ROM (`a7c23bb97`); goes on with that way as a hint. `hyssop/end-11/`.
- **`river` went from the Scientist to the stolen Sapphire in 10 minutes, then stopped at the arrow floor of Five Island's warehouse** (19th part, 16 min, clock 279 -> 295; 23:44 on the game's clock from New Game; ROM of `5c9d96c64`; with the route-finder). Icefall Cave at 285, Dotted Hole at 288, warehouse open at 289. Species 60 -> 62. No battle lost.
  - The order of steps now in the FAQ (`f935ad72e`) is right up to the warehouse, played this way.
  - Good: the cracked ice of Icefall Cave, the theft in the Dotted Hole. Dull: Zapdos 68 knocks out nearly everything in one hit; the warehouse, "because I couldn't see the arrow layout as a whole".
  - The way through the arrows, by a search on the map: `supervisor-tools/spin-floor.py`. The play tool's `map` and `goto` don't know arrows. This is FireRed's own floor; a next player tries the way. `river/end-19/`.
- **Gold on the way out of Violet City is a wall for a team of one: three losses in a row for `sage`** (second part, 12 min, clock 48 -> 60; 2:46 on the game's clock since the Summons; ROM of `5c9d96c64`; from the screen). Totodile 16 against Gold's Pidgey 12 and Chikorita 15, whose Razor Leaf took all of Totodile's 41 HP in one hit. The others were level 3 to 7. The third try came close: Pidgey's Sand-Attack made Chikorita miss. Then no Potions, no money, and a Hoppip without an attack.
  - Gold always has the starter that beats the player's. `wren` lost here twice with Quilava 16, then won at once with a level 7 Bellsprout beside it. `hyssop`, `laurel` and `aster` passed on the way.
  - Three losses left it with no money. `sage` wants no opening talk at the rematch, and a line from Falkner or the aide that names Azalea Town; it found that name on a signpost.
  - It has a Bicycle and a Pokedex with about 80 species although the story says all was stolen. The Bicycle is by design: Key Items stay with the player (`docs/johto-status.md`). `sage/end-2/`. A fresh player prepares for up to 15 minutes, then tries again.
- **`bramble` crossed Ice Path's first floor in 6 minutes with one hint and the FAQ, then stopped at the boulders below** (sixth part, 11 min, clock 177 -> 188; 8:58 on the game's clock since the Summons; ROM of `5c9d96c64`; from the screen). No battle lost. The hint, for the way from the first strip of ice: "go straight up until a wall stops you, then always left". The FAQ's steps 2 and 3 worked "exactly as written"; step 4's corridor confused it, as it stood in it already.
  - At the boulders: "FAQ says why, not how". It pushed one beside a hole where rocks blocked the last step.
  - The supervisor's first list of pushes for the boulders was wrong in its order; see the later entry. An answer in the FAQ was wrong too: a boulder can only reach the hole nearest to it, not any hole (corrected in `e0cffc0ed`).
  - It opened the CHEATS menu once by mistake and changed nothing. `bramble/end-6/`.
- **Gold's battle at the Lighthouse, a few seconds later: it starts, and `hyssop` won it on the first try.**
- **A home-made team gets one opponent further on each try at the Johto League: `laurel` beat Will, Dori and Andrew and lost to Karen** (15th part, 29 min, clock 229 -> 258; 24:31 on the game's clock since the Summons; ROM of `5c9d96c64`; with the route-finder). Six Pokemon caught or raised in Johto: Gyarados 66, Suicune 64, Ampharos 58, Ursaring 53, Meganium 53, Piloswine 50. A planned retry with a limit of three losses, all used:

  | Try | At minute | Beat | Lost to |
  |---|---|---|---|
  | 1 | 239 | Will | Dori |
  | 2 | 245 | Will, Dori | Andrew |
  | 3 | 253 | Will, Dori, Andrew | Karen |

  - Before this part the same team had lost to Will three times. Ten minutes of preparation changed that: Strength on Gyarados in place of Ice Beam (Dragon Dance makes it stronger), an Ursaring caught in Victory Road, and healing items. The levels hardly moved.
  - "The fights are close and interesting"; best was Andrew. Dull: money. It fought Poke Fan Brandon on Route 34 about 24 times for 1,600 each with the VS Seeker.
  - It writes that a loss takes all the money. Not quite: from `game/src/overworld.c` a loss costs at most the highest level x 120 (here 7,920), and each of the Elite Four pays about 5,900. The third run ended with 10,600 left. Losing early is what empties the purse.
  - A fresh player tries again with the same limit. `laurel/end-15/`.
- **Not a fault, but it looked like one: the Scientist before the Dotted Hole** (`river`, 18th part, 6 min, clock 274 -> 279; 22:58 on the game's clock from New Game; ROM of `5c9d96c64`). He stands on the only tile from which CUT opens the door, and he says nothing about why. He leaves after the player has helped Lorelei against Team Rocket in Four Island's Icefall Cave (`FLAG_HIDE_RUIN_VALLEY_SCIENTIST`, set only there; `FourIsland_IcefallCave_Back/scripts.inc`). FireRed's own order; the supervisor had pointed the player to the wrong place first.
  - The Sevii Islands quest is now on the road to Johto, so its order belongs in the FAQ. Suggested. `river/end-18/`. A fresh player goes on with that hint.
- **To the Radio Tower's Director, almost: `tansy` beat Silver and ran out of time in the warehouse** (seventh part, 45 min, clock 194 -> 239; 12:24 on the game's clock since Route 34; ROM of `5c9d96c64`). Typhlosion 56, Gyarados 42, Ampharos 35, Kingler 31, Pidgeotto 26; money 120,952. No battle lost; it stopped in one that it would probably lose. Paused for now: fewer players while the account's usage window fills.
  - Best: Silver in the Underground, "great fight". The two in-game pointers that worked: the radio, and the man outside the tower.
  - Lost time: Route 36's hedges and Route 35's east lane (14 min; the way is the western gatehouse and the National Park), finding the tower in Goldenrod (5 min; `bramble` needed 8), and which shutter had moved (8 min).
  - Its strongest Pokemon is 14 levels above the next: it trained nobody and bought nothing with its money. `tansy/end-7/`.
- **FAULT, blocks the game until a reset: Gold's battle at the Lighthouse door may never start** (`hyssop`, tenth part, 19 min, clock 246 -> 265; 11:59 on the game's clock since the Summons; ROM of `5c9d96c64`). Repeated exactly, cause found, and two ways to fix it tried: `game-faults/gold-lighthouse-freeze/README.md`. It depends on chance: 2 of 9 tries from the same spot. Thirteen other scenes share the gap in the scripts. Reported to the development session at once.
  - Before it: all five Kimono Girls beaten without a loss, "the best part"; Surf on Poliwag; about 9 min to find the way through Route 38. Pidgeotto 33, Graveler 28, Bayleef 24, Poliwag 9, Togepi 5. `hyssop/end-10/`.
- **From 15 to 60 species in 31 minutes: `river` has the National Pokedex and gave Celio the Ruby** (17th part, with the route-finder, 43 min, clock 231 -> 274; the game's clock went from 19:56 to 22:46, the Ruby included). 20 at 236, 30 at 244, 40 at 250, 50 at 257, 60 at 262.
  - Best value: the Safari Zone (10 species in 4 min), stones and gifts (Eevee, Kabuto, Hitmonlee, Lapras), weak Pokemon led in Saffron's Dojo (5 evolutions in 2 min).
  - "Mostly good, because something new turned up every few seconds." Dull: running from Doduo and Pidgey, the PC. It adds that the hunt took a great many inputs. It knew FireRed and used that; a person without that knowledge needs longer.
  - So the 60 is a side trip of under three hours on the game's clock, not a wall, for a player who knows the number and where to look.
  - Stopped in Six Island's Ruin Valley, looking for the Dotted Hole. No losses. Tool fault: `use STONE WHO` prints "list.index(x): x not in list" although the stone works. `river/end-17/`.
- **Falkner on the third try with almost one Pokemon: `sage`** (first part from the Summons, 48 min; 2:14 on the game's clock; ROM of `5c9d96c64`). Totodile 15, Pidgey 4, Sentret 3. Told to catch and swap freely, it caught two and trained neither.
  - Best: the robbery ("angry, want them back"), then the duel with Gold, "the humiliation turns into a fun fresh start". Oak on the pier: "a real fight", won on the first try.
  - Two losses to Falkner without a single healing item: "coming from a Champion team, I forgot the shop existed". Eight Potions won it, with 5 HP left.
  - **Night colors:** on Route 30 the dark tint made the gaps between the trees harder to see for this player, who set TIME to day in OPTION; the FAQ told it how. `hyssop` found them readable. A person sees more of a screen than these players do.
  - Lost time: Cherrygrove's exit to Route 30 (3 min), Mr. Pokemon's turn (5 min), Route 29's ledges. `sage/end-1/`.
- **The last Rocket Executive beaten: `bramble` cleared the Radio Tower** (fifth part, 28 min, clock 149 -> 177; 8:46 on the game's clock since Olivine; ROM of `5c9d96c64`). First try after preparing: Surf and Ice Beam from its own bag on Gyarados, 33,400 spent on Revives, Super Potions and Full Heals; two Super Potions used, no training.
  - It then missed the Tin Tower's way in, went by the FAQ's list to Route 44, and stopped on Ice Path 1F: with the FAQ's steps it did not get from the first strip of ice onto the big sheet. Ampharos 51, Typhlosion 47, Gyarados 45, Pidgeot 40, Poliwhirl 39. No losses. `bramble/end-5/`.
- **May blocks Sabrina: `heath` lost three times in a row to her, no new Leader** (eighth part, 29 min, clock 150 -> 179; 9:33 on the game's clock in all; ROM of `5c9d96c64`). Typhlosion 68, Ampharos 67, Mew 70, Piloswine 63, Gyarados 62, Noctowl 57 against 71-76. Money 548. Paused: three losses, no money, and its team is well below hers.
  - She stands between Saffron's Gyms and fights without asking, as designed (`docs/masters-league-plan.md`). Gold in Vermilion does the same. Both times the player wished for a way to say "not now"; suggested before as an idea for after the release.
  - Best moment: after two losses to Swampert it taught Mew SolarBeam, from a TM lying in the room where Mew was caught, and beat Swampert in one hit. Milotic's Recover then outlasted the team.
  - Dull: 6 min to walk out of the Mansion, whose switch had closed the way back; Koga's invisible walls, not solved in 4 min; no way found to Celadon's Gym door in 2 min (FireRed's own maps; not checked).
  - **In all, `heath` won 3 of 8 Leaders in about 180 min** on a prepared Johto Champion's save, with levels 57-70. The Masters League asks for training that this player did not do. `heath/end-8/`.
- **18:35 UTC: `laurel` goes on in place of `heath`**: a team caught and raised since the Summons, stopped by Will on 2026-12-23 after three losses. With the route-finder (assisted) as before; own preparation, then at most three more losses in the League, a planned experiment. Moved from `e86f04621` to the ROM of `5c9d96c64` by saving in the game; place, party, money and badges matched.
- **Morty beaten: `hyssop`'s own team has the Fog Badge** (ninth part, 23 min, clock 223 -> 246; 11:20 on the game's clock since the Summons; ROM of `5c9d96c64`). Fourth try in all, first after preparing. Pidgeotto 32, Graveler 26, Bayleef 23, Poliwag 9, Togepi 5.
  - **What it chose:** Route 38, new ground to the west: Trainers at 25-29 for experience and money, Geodude into Graveler with the Exp. Share, then four Super Potions, a Revive and two Awakenings. About 14 min, one loss to a Trainer there. "Route 38 felt like a fresh start after three losses."
  - So two levels, one evolution and a small bag turned three losses into a win. No change to Morty is proposed.
  - **Then no way on:** the FAQ names the Dance Theater, but the player did not find it in 4 min. It stands straight above the Pokemon Center with a sign at its door (map checked): not a fault. Morty names no next goal; a townsperson mentioned the Lake of Rage. `hyssop/end-9/`. A fresh player goes on with that one hint.
- 18:27 UTC: main's new FAQ entry on the Radio Tower and the warehouse (`ca4c65dbb`) is with all running players.
- **The last Rocket Executive in the Radio Tower stopped `bramble`: three losses in a row, the last with only Houndoom left** (fourth part, 41 min, clock 108 -> 149; 7:42 on the game's clock since Olivine; ROM of `5c9d96c64`). Ampharos 49, Typhlosion 47, Gyarados 44, Pidgeot 40, Poliwhirl 39 against Golbat 45, Nidoking 46, Muk 45, Mightyena 46, Houndoom 48. The two Executives before him fell on the first try.
  - **It had 76,828 in money and bought no Revives; it did not train or change the team.** A fresh player may prepare and try up to three more times, a planned exception to the three-loss pause.
  - **He has beaten all four players whose fights with him are on record at least once:** `laurel` and `fennel` won on the second try, `wren` and `bramble` lost three in a row first. A hard end to this chapter; since preparation settled it before, no change is proposed.
  - Good: the Director's rescue led straight to a clear goal (the card for the shutters); the Wobbuffet fight. Dull: about 9 min to find the Director, about 9 more on the tower's split floors. It never opened the FAQ, which has the warehouse's switches but not the Director's room or the way through the tower; suggested to the development session.
  - It thought it odd that the false Director still names the hiding place after the rescue. The line belongs to a beaten opponent and does not block anything. `bramble/end-4/`.
- **Mahogany's hideout and Pryce, blind with the FAQ at hand: `tansy` won its seventh badge without a loss** (sixth part, 36 min, clock 158 -> 194; 9:51 on the game's clock since Route 34; ROM of `5c9d96c64`). Typhlosion 50, Gyarados 42, Ampharos 34, Kingler 31, Pidgeotto 26.
  - **The FAQ's way to the boss's door "worked at once"**, after 3 min among the walls. The player before it had stopped there.
  - Best scenes: Lance stepping in; the Electrode that blew up everyone but Krabby, whose Mud Shot finished them; Krabby evolving on the way out; Lance's "you'll bring them home" about the stolen team; the radio takeover, "very clear new goal".
  - Dull: about 6 min to walk out after the story was over, with the floor traps still on and floors that look alike. It wishes that Lance led the way out, or that the traps stopped.
  - Pryce: Dewgong 42 beat Ampharos, Typhlosion beat all five. About 2 min to come to a stop beside him on the ice. `tansy/end-6/`. A fresh player goes on to the Radio Tower.
- **From New Game, the road to Johto now asks for 45 catches: `river` found Lostelle, then stopped by choice** (16th part, 7 min, clock 224 -> 231; 19:56 on the game's clock from New Game; from the screen alone, with a hint about the forest). It owns 15 species and has seen 124; Oak wants 60 for the National Pokedex and 80 for Johto. "I'm curious about Johto, but not enough to fill a Pokedex for it."
  - It heard no number in the game; it knew 60 and 80 only from the FAQ. Oak's lab gave a rating and an old line about the aide with FLASH.
  - It skipped through some of the thanks and Bill's words, so it may have missed a pointer. It wishes that Oak or Celio named the numbers and showed how far along it is, or that the numbers were lower.
  - One player, and one that caught little on its way: the FAQ of that time did not tell anyone to catch as they go; it does now.
  - Good: the lost girl's father turning out to be the man who wanted the Meteorite. No losses. `river/end-16/`.
  - **Next, assisted again:** the route-finder is back for one measured part, to learn how long 15 -> 60 takes.
- **Morty stopped `hyssop`'s own team: three losses in a row, the last two close** (eighth part, 27 min, clock 196 -> 223; 10:29 on the game's clock since the Summons; ROM of `5c9d96c64`). Pidgeotto 30, Geodude 24, Bayleef 23, Poliwag 9, Togepi 5 against 25-29. The third time it beat three and had Gengar at about half. Sleep, confusion and Morty's healing decided it. Money 0. It had not trained on purpose.
  - Silver in the Burned Tower fell on the first try with one Pokemon chosen for each of his. The hint about the posts was enough.
  - **Morty so far:** `wicket` and `laurel` won on the first try, `wren` and `tansy` on the second, `dill` and `hyssop` lost three times. The winners' teams were about as strong (Pidgeotto, starter and a third at 24-32); `laurel` brought three Revives. So he is a real test, not a wall. A fresh player may prepare as it likes and try up to three more times, a planned exception to the three-loss pause.
  - **No goal after the beasts:** Eusine's farewell speaks only of Suicune (read in the scripts too); the player assumed that Morty was back. It asks for one line that names the Gym.
  - Tiring: each fall through the Gym's floor means the whole way again. `hyssop/end-8/`.
- 18:05 UTC: main's fix to the way down to Mew (`3d59a19fb`) is with all running players.
- **Mew caught by a player who followed the FAQ: `heath`, ten minutes** (seventh part, clock 140 -> 150; 7:53 on the game's clock in all; ROM of `5c9d96c64`). Level 70, one Flamethrower, a burn and four Ultra Balls. Two players without the FAQ had given up after about 25 min together. Screens: `heath/mew/caught.png`; not saved by the player, end state in `heath/end-7/`.
  - **One missing line, checked:** step 2 of the way down works only while the statues are **dark**, as they are at first. With the switch left pressed, the stairs from the first floor do not reach the second floor's top-left stairs; the statue near where you arrive opens the way (tried from `heath/end-6/`, path searched before and after pressing). Anyone who pressed a statue while looking around meets this.
  - The player could not tell red eyes from dark ones and counted presses. In the picture they differ, but only by a few pixels: `heath/mew/statue-eyes.png` (left red, right dark).
  - It also wanted: how many REPELs (one MAX REPEL was not enough), "stand below the statue", and "just right of the entrance hall" for the first stairs. A first-floor person, SCIENTIST TED, is a fight on the way.
- **18:00 UTC: the player guides on main now name the 60 species** (`eee2e894d`, the day's second FAQ fix from `river`'s game); all running players have the new pages. New: **`sage`**, from the Summons, the WATER starter, a player who catches and swaps what interests it, from the screen with the FAQ at hand. `heath` goes on with the Masters League.
- **From New Game past the credits: `river` had no goal, went to the Sevii Islands by the FAQ, and got lost in Berry Forest** (15th part, 23 min, clock 201 -> 224; 19:40 on the game's clock from New Game; normal release ROM at `5c9d96c64`, from the screen alone). Zapdos 65, Blastoise 59, Alakazam 46, Snorlax 45, Fearow 28, Diglett 21; 124 species seen, **15 owned**. No losses.
  - After the credits Oak speaks of "exotic locales" and names no task, as in FireRed. The FAQ named the next step; Bill was waiting on Cinnabar because an earlier part had turned him down.
  - **Gap in the FAQ, from the scripts:** its steps to Johto do not mention that the Ruby-and-Sapphire quest needs the National Pokedex, which Oak gives only for **60 Kanto species owned** and after One Island (`PalletTown/scripts.inc`, `PalletTown_ProfessorOaksLab/scripts.inc`). Oak gives no number ("When you manage to fill it some more"), and Celio only says he is working on his machine. As in FireRed, but here Johto lies behind it. With 15 species this save would stop there. Not yet reached in play.
  - Fun: the new islands, the lost girl, the bikers. Dull: fights won in one hit, the cliffs before Bond Bridge, look-alike corridors in the forest.
  - Checked, no fault: the way from where it stopped to the girl is open, 62 steps (walked with the route-finder). `river/end-15/`.
- **Mew again: `heath` gave up in the Mansion a second time, without opening the FAQ** (sixth part, 13 min, clock 127 -> 140; 7:34 on the game's clock in all; `5c9d96c64`). So the FAQ's directions are still untested; the next player is told to look them up.
  - It liked the statues and the doors that change; the rest was dull: a small view of corridors that look alike, and wild battles.
  - A statue answers only when faced from directly below, as in FireRed; from the side it is silent, and the player nearly wrote it off. It wanted a rumble or a line saying what opened.
  - Two blind tries, about 25 min, no way down found. `heath/end-6/`.
- 17:50 UTC: main's new FAQ list "where to go after each Johto badge" (`4112d47a0`) was put in front of all running players.
- **To Ecruteak with the FAQ at hand: `hyssop` found the way, 13 min late, and stopped ten steps from its rival** (seventh part, 33 min, clock 163 -> 196; 8:56 on the game's clock since the Summons; `33b3d6085`). Pidgeotto 25, Bayleef 23, Geodude 22, Poliwag 9, Togepi 5. No losses; Sudowoodo fell to three Razor Leafs.
  - **"What next?" is the question the FAQ does not answer.** After Whitney nobody it met named a goal; it opened both player pages for that and found none. An "odd tree" in the table of HM moves was its only lead, until a woman in the flower shop asked about the tree. Before it, `tansy` and `bramble` found no next goal in Olivine after Jasmine. A list of the next step after each badge was suggested to the development session.
  - The best part: "three people each gave one piece, and the reward was visible on the map".
  - The Gym says Morty is "absent" and not where he is; a sign led it to the Burned Tower.
  - Checked, no fault: the route-finder walked from where it stopped to its rival's scene in about ten steps; the picture shows posts and floor clearly. `hyssop/end-7/`.
- **The usage window began again at about 17:30 UTC; five players now, all from the screen with the FAQ at hand, on `5c9d96c64`** (since `33b3d6085` only documents changed): `hyssop` (Burned Tower and Morty), `tansy` (the Mahogany hideout's end), `bramble` (the Radio Tower's end, then Blackthorn), `heath` (Mew, now that the FAQ has the way) and `river`, whose journey from New Game goes on after Kanto's credits. `river` now plays the normal release ROM and has no route-finder any more. Saves were moved by saving in the game (`river`: the game's own save at the Hall of Fame); places, parties, money and badges matched.
- **Whitney, blind, with a hint about the maze: `hyssop` won the Plain Badge on the second try** (sixth part, 20 min, clock 143 -> 163; 7:15 on the game's clock since the Summons; `33b3d6085`). Geodude 22, Pidgeotto 20, Bayleef 20, Poliwag 8, Togepi 5: all its own.
  - Geodude beat Clefairy 22, Teddiursa 23 and Miltank 24 alone: it resists Miltank's attacks and is female, so Attract fails. Defense Curl, Magnitude, Rock Throw and about five Super Potions; no training. First try lost with Geodude already down (Selfdestruct chosen by pressing A too fast).
  - **Whitney: five of five players have won,** on tries 7, 2, 2, 3 and 2.
  - With the hint the maze took 3 min instead of more than 8.
  - **Then it could not get out: two of two blind players were stuck in this Gym after winning.** The supervisor walked its game out by the way in (intervention); the way is open. The FAQ now has the way, and says to go back the same way. A way out after the badge would be an idea for after the release.
  - Nobody it met named the next goal; it had not asked in the city yet.
  - Small, harmless, confirmed in the code: the Department Store's banner says "GOLDENROD CITY 1F". Celadon's store has its own name for this ("CELADON DEPT."), Goldenrod's does not.
  - `hyssop/end-6/`. **Goes on with the FAQ at hand** (as on main at `5c9d96c64`), as `tansy` did.
- **Goldenrod's Gym, blind: `hyssop` never reached Whitney** (fifth part, 18 min, clock 125 -> 143; 6:27 on the game's clock since the Summons; `33b3d6085`). Geodude 21, Bayleef 19, Pidgeotto 18, Poliwag 8, Egg. No losses.
  - With the hint it was out of Ilex Forest in 2 min. Route 34's three Trainers were fun.
  - Then 8 min in the Gym's maze, "the worst of the game", seeing Whitney several times across a gap.
  - **Two of two blind players had trouble with this maze:** `dill` wandered for more than 5 min before it reached her (at 18 min on its clock, shopping included), needed about 2 min on a later visit, and could not find the way out after winning. The others (`wren`, `laurel`, `briar`) used the route-finder.
  - **Checked, no fault.** The picture matches the walls: the thin brick lip along the top of each pit is where one cannot step. The supervisor walked the way from the entrance to Whitney, 73 steps around the outside (`hyssop/goldenrod-gym-way.png`). These players read such edges worse than a person would, so this does not show that people will get lost.
  - The play tool's route-finder again chose the east side and stopped behind a beaten Trainer; walking it in steps works (known fault, for LouiOuigie/PokemonTBD#88).
  - Nobody named Whitney or Goldenrod as the next goal: the road leads there and the Gym's sign has the name.
  - **Intervention:** the next player starts with the way as a friend's hint. `hyssop/end-5/`.
- **Ilex Forest, blind: `hyssop` beat Silver, brought the Farfetch'd home and then lost its way 35 steps from the exit** (fourth part, 14 min, clock 111 -> 125; 5:50 on the game's clock since the Summons; `33b3d6085`). Geodude 20, Bayleef 18, Pidgey 17, Poliwag 6, Egg. No losses.
  - Good: Silver's ambush in Azalea ("the best fight of the session"), the "fun little hunt" for the bird, Erika at the shrine.
  - After the shrine nobody and no sign gives a direction. **Two of two blind players lost time here:** `quince` about 7 min, `hyssop` gave up after about 5.
  - **Checked: the way is open.** The route-finder walked from where it stopped to the north gate: up to the top edge, left along it, down and left to (3,7); 86 steps from the shrine. The FAQ covers the bird, not the way out; sent to the development session.
  - About 3 min to get out of Azalea's Gym after the badge: the girls stand in the middle entrance.
  - **Intervention:** the next player starts with that way as a friend's hint. `hyssop/end-4/`.
- **A team of its own to the second badge, blind: `hyssop` got the Hive Badge** (third part, 37 min, clock 74 -> 111; 5:25 on the game's clock since the Summons; `33b3d6085`). Geodude 20, Bayleef 17, Pidgey 16, Poliwag 6, Egg.
  - Bugsy on the second try: four Super Potions, Rock Throw for Butterfree and Scyther, Bayleef's poison for Pineco.
  - "The best moment of the session": Max in the Slowpoke Well sends out its own stolen Charizard, level 74. It understood that the battle cannot be won and that the Rockets leave all the same.
  - Every goal had a source: the road sign and Gold for Azalea, a woman for Kurt, Kurt for the well, the nurse for the Gym. Wanted: a sign on Kurt's house.
  - Dull: Union Cave, about 13 min. It came out at the north entrance first; floor, platforms and ledges look alike to it.
  - **Evening and night colors, first blind player:** evening from about 4:35 of play, then night. "A bit darker but still readable"; signs, roads and people can be made out (`hyssop/colors/`). No trouble from them.
  - Checked, no faults: "not very effective" was Koffing's Smog on Geodude; the two girls in the Gym's middle entrance stand there from the start, and the way round the top is open.
  - `hyssop/end-3/`. **Goes on** on the same build; since then main has changed no game code.
- **Mew, blind: Blaine's hint hooked `heath`, and the Mansion's maze stopped it** (fifth part, 17 min, clock 109 -> 126; 7:05 on the game's clock in all; `126e74a45`). It had beaten Blaine before Mew was in the game; the hint came all the same.
  - "That hooked me at once: a specific question, with a place attached, from someone I had already beaten." The old diary ("MEW gave birth") told it what the pink thing was: "the best moment".
  - Then about ten minutes of maze that "felt like a chore": wild battles, no Repel, and no sign of which shutter a statue moves. It gave up on the ground floor.
  - **Checked: the way is open.** The project's own checks warp into the basement, so the supervisor walked it from `heath`'s save, with wild battles off: 3F's statue, off the balcony, the 1F stairs, two statues in the basement, the new diary page, and Mew's battle starts. `heath/route-check/`; `supervisor-tools/mansion-way-down.py` finds a way from either switch setting, about 230 steps. The catch was not repeated.
  - The FAQ names the basement but not the way; the way was sent to the development session. `heath/end-5/`. Paused.
- **`hyssop` goes on on `33b3d6085`,** the first blind player on the build with evening and night colors.
- **The Grass starter, blind: `hyssop` found its own answer to Falkner and won** (second part, 25 min, clock 49 -> 74; 3:42 on the game's clock since the Summons; `126e74a45`). Geodude 16, Chikorita 15, Poliwag 6, Pidgey 3, Egg: all its own, from the Summons.
  - It looked for something birds cannot hurt, found Dark Cave, and caught Geodude with the first ball. One loss with Tackle only (Geodude 9); then a little training to 11 for Rock Throw, and Geodude beat Falkner alone.
  - "What made the difference: Geodude, and especially Rock Throw." 13 min of preparation, "mostly fun", because it felt like its own plan working. The idea came from knowing the types; nothing in the game pointed to it.
  - So Chikorita is hard at Falkner but not stuck: three losses to him in all, 220 of money at the lowest.
  - Slow places: the way out of Violet City to the east, Route 32's rows of trees, and Union Cave, where it ran out of time looking for the exit.
  - Checked: the spot on Route 32 where it "couldn't step down" has a bush right below; the gap is one step to the right. No fault. `hyssop/end-2/`. **Goes on** on the next build.
- **Masters League, blind: `heath` took a break from Misty, met Gold in Vermilion and lost to them twice** (fourth part, 12 min, clock 97 -> 109; 6:23 on the game's clock in all; `126e74a45`). With an earlier loss that makes three in a row, the second very close: only Politoed 71 left, low on health.
  - "The best thing I found": Gold's cap past a fence made it curious; the tree that can be CUT was the way in.
  - Talking to Gold starts the battle without a question, also after a loss. That is how the script is written. The player would have liked a "Ready?" and to know what winning leads to. No fault.
  - Brock and Roxanne offered rematches only. Money still 0, so no Revives: a player who has lost everything has little to rebuild with. `heath/end-4/`. **Goes on to Blaine.**
- **Goldenrod to Ecruteak, blind: `dill` opened the road and lost three times in a row to Morty** (third part, clock 50 -> 102; 4:51 on the game's clock since Route 34; `7f6b459b1`). Quilava 28, Flaaffy 26, Pidgeotto 24, Drowzee 21 against Morty's 25-29. Best try: three of four down, Gengar damaged.
  - It went back three times without buying an item or training: "much of the difficulty was my own preparation".
  - Every step had a pointer: the flower shop's owner for the tree, Floria for the water, a sign for the Burned Tower. Floria's second talk looked like a dead end until it spoke to her sister. Nobody it met said where Morty was.
  - Good: the tree that was a Sudowoodo, Silver, Morty. Dull: the mazes (the National Park's exit, the Burned Tower's posts, the Gym's invisible floor, about 4 min each at most).
  - Paused. `dill/end-3/`.
- **The sixth wave ended at 14:50 UTC.** Fourteen players, no crash, freeze or lost progress. Active player time over all waves is now about 2,600 min: focused 65%, Summons onward 26%, New Game 9%. Report: see LouiOuigie/PokemonTBD#77.
- **`clover`, seventh part, assisted: Champion of Johto and the Reclamation won, both on the first try** (clock 155 -> 182; 16:19 on the game's clock since Blackthorn; its own build of `39412083d`). Poliwrath 76, Typhlosion 72, Ampharos 66, Piloswine 66; Pidgeot 57 and Ursaring 56 hardly fought.
  - **Which team this is:** the five that the Blackthorn start supplies, from 50-53, plus an Ursaring caught in Victory Road. Trained and taught in play, not caught in play. The one team built up naturally from the Summons to the credits is still `wren`'s.
  - It trained once more (Poliwrath 68 -> 75, Typhlosion 63 -> 68, Ampharos 60 -> 66, Piloswine 62 -> 66), bought 3 Full Restores and 4 Revives, and then lost no battle to the League or to Max.
  - In all: 8 losses on the way (Gold 1, Will 4, Karen 1, Silver 2) and about 11 of the 16 hours after its first meeting with Will.
  - Max: "the best part". Snorlax was the hard one, with Rest and Max's items; Blaze refused to attack. "The League was easy after training, and the grinding was dull."
  - Checked by the supervisor in its save: the whole stolen team is in the PC (Charizard, Lapras, Snorlax, Jolteon, Nidoking, Dragonite). No items came back to the bag; the prepared starts are not known to have any to give back, and `tools/tests/check_reclamation.py` covers that.
  - The game named each next step: Lance, Giovanni's "Go home, CHAMPION", Mom for Oak's laboratory, Gold for Indigo Plateau. `clover/end-7/`.
  - Play tool, for LouiOuigie/PokemonTBD#88: after `use` in battle, `switch` finds the cursor on BAG and stops; `use` at "change POKeMON?" does nothing and says nothing; the first `travel` after a Trainer battle names that battle's last Pokemon.
- **With the FAQ at hand: `tansy` went from Olivine to the bottom of the Mahogany base, no lost battle** (fifth part, clock 125 -> 157; 8:03 on the game's clock; `7f6b459b1`). It played from the screen and could open `docs/player/faq.md` and `getting-started.md` at will. Typhlosion 48, Gyarados 42 (the red one, caught), Ampharos 31, Krabby 30, Pidgeotto 26.
  - **It opened the FAQ once, and the FAQ was right:** the hint about the diamond tiles was enough for the first floor, the "Show me" for the second.
  - **What the FAQ lacked:** the way to the boss's door, in sight but walled off. It stopped there, with both passwords. The supervisor walked it: the top right tile up, left along the whole top corridor, down again. Suggested to the development session as one more "Show me".
  - It never opened the FAQ for "where next": the old rumour of the Lake of Rage was enough to set out, and a man in Mahogany's Center confirmed it.
  - Loved: Lance and Dragonite in the shop. Exciting: the red Gyarados. Dull: the trap floor's battles, Route 43's rows of trees. `tansy/end-5/`.
- **Masters League, blind: `heath` beat Lt. Surge on the second try, then lost three more in a row to Misty** (third part, a planned experiment, clock 56 -> 97; 5:26 on the game's clock in all; `7f6b459b1`). Three of eight Leaders done. Ampharos 67, Typhlosion 65, Piloswine 63, Gyarados 62, Sudowoodo 58, Noctowl 57; money 0.
  - **Misty has a sixth Pokemon, Kyogre 71,** seen for the first time here. So the losses of the second part, "down to her last Pokemon", were further from a win than that player thought. Best now: Kyogre at about a quarter.
  - Kyogre's entrance was "the best moment of the session": it paid off Misty's line about something down in the sea. Zapdos, at Surge's, was a good surprise too.
  - It prepared by shopping (10 Full Restores, 10 Revives at Indigo Plateau) and by winning Thunderbolt from Surge. It did not train or change the team, though it was told it could.
  - Money is the brake: 53,992 at the start, 0 at the end; one Full Restore is 3,000. A lost battle with Gold outside Surge's Gym took 7,800.
  - "I would play on, but not straight back into Misty": five known Pokemon before a new idea can be tried on the sixth.
  - Paused. `heath/end-3/`.
- **Pryce and the Radio Tower, blind: `bramble` won the Glacier Badge on the first try and stopped inside the takeover, still without a lost battle** (third part, clock 54 -> 107; 5:41 on the game's clock since Olivine; `7f6b459b1`). Ampharos 48, Typhlosion 45, Gyarados 43, Pidgeot 39, Poliwhirl 39.
  - **The Mahogany base was not finished:** three Electrodes were left. The player before it had stopped sure that all was settled, and this one says of Lance's "Leave this side to me": "nothing said to beat them". Checked in the script: Lance does say so, just before ("We have to make all the ELECTRODE faint… let's split the job"). The player before it had that scene and pressed past it. No fault.
  - The radio broadcast outside the Gym: "excellent, the best moment". Silver underground: "the best fight".
  - **About 8 min to find the Radio Tower:** a person in Goldenrod calls it "a landmark" without a direction, and Fly lands at the Center. It asked for "north-west of town".
  - **The shutters, about 4 min:** it opened them partly from memory of the older games, as `fennel` did. Of four blind players there, one solved them from the screen (`yarrow`), two leaned on memory, one gave up (`cedar`). The FAQ explains them; this player did not have it.
  - It names Lance and Pryce as places where a next goal was missing, and says that it may have pressed past lines.
  - Paused healed in Goldenrod's Center, the real Director not yet found. `bramble/end-3/`.
- **`clover`, sixth part, assisted: the prepared Blackthorn team, trained in play, beat the whole Johto Elite Four twice, and lost twice to Champion Silver** (clock 103 -> 155; 4:51 -> 11:55 on the game's clock). The second loss was very close: Piloswine, the last one standing, took out Swampert, Crobat and Magneton.
  - Levels when it beat Will at last: Typhlosion 60, Ampharos 57, Poliwrath 53, Pidgeot 51, Piloswine 50, after 8 min of its own preparation. At the last run: Poliwrath 68, Typhlosion 63, Piloswine 62, Ampharos 60, Pidgeot 57, Ursaring 56. Silver: 59-63.
  - **Preparation is what changed it:** Flamethrower at level 60, Thunder, Earthquake from an item ball in Victory Road ("the best find of the session"), Revives bought with sold balls. Then seven hours on the game's clock, battles included.
  - Its view: the Champion is hard "mainly because you arrive straight from Karen with no shop or heal in between".
  - Fun: beating Karen, finding Earthquake. Dull: the same wild fights in the same patch of cave, and all four again after each loss to Silver.
  - Eight losses in all since Victory Road (Gold 1, Will 4, Karen 1, Silver 2): the run's limit. `clover/end-6/`. **Continues as a new planned experiment:** up to 20 min of preparation, at most three more lost runs, and on into the Reclamation if it wins.
  - Play tool, for LouiOuigie/PokemonTBD#88: `switch` during Mean Look leaves the party screen open and calls it a fainted-Pokemon screen.
- **The floor numbers work: `tansy` climbed the lighthouse from 3F to the top in about 8 min and delivered the medicine** (fourth part, clock 96 -> 125; 6:19 on the game's clock; `7f6b459b1`, moved there by an in-game save). The player before it had given up on the same climb, on the build without numbers, after about 7 min. This one was not told about them.
  - "LIGHTHOUSE 2F/3F/4F" was "the most useful clue in the building. It fades quickly." Two players are not a proof, but this is the result the change was made for.
  - What it still guessed: that dropping through a hole beside a Trainer on 4F is the way on, and which ladders go up.
  - **Jasmine fell on the third try**, "the best part of the session, because planning and team order decided it": a Rare Candy made Flaaffy an Ampharos for Omastar, and Typhlosion was kept for Scizor. Typhlosion 45, Ampharos 30, Krabby 30, Pidgeotto 26.
  - It then looked about 7 min for the next place and found none named; its best guess, the Lake of Rage, is right. Louie has decided that no hint is added in Olivine. `tansy/end-4/`.
  - **Next, something new:** the same save with the FAQ and "Getting started" to open whenever it wants help, as a real player could.
- **The Summons to Falkner with Chikorita, blind: `hyssop` lost to Falkner twice and paused** (49 min; 2:27 on the game's clock; `c5bd8d742`). Chikorita 13, Poliwag 6, Pidgey 3. His Pidgey 12 alone beat all three, both times.
  - The Grass starter is the hard one here, as in the original: Falkner's birds resist it. It trained only the starter. `aster` (Cyndaquil 16) had won on the first try.
  - The goals were "clear throughout. Someone always named the next place." Best: losing everything on the ship, "a real gut punch".
  - Dull: Route 29, about 11 min among the ledges the first time, then back and forth. That makes at least six players who lost time there.
  - Paused with the party healed in Violet City; next would be training. `hyssop/end/`.
- **Out of Goldenrod's Gym, blind: `dill` beat Whitney and then could not find the way out** (second part, clock 40 -> 50; `7f6b459b1`). It had walked in by trial and error; losses had always put it back at the Pokemon Center, so nobody had walked out before.
  - **Not a fault: the way is open.** The supervisor's route-finder walked from Whitney, and from where `dill` stopped, straight out of the door, with every Trainer where the battles had left them. `dill`'s complaint: "floor art doesn't show which edges block".
  - Its suggestion, not made: a short way out once the badge is won.
  - **Intervention:** the supervisor walked it out; a fresh player goes on from the street. `dill/end-2/`.
- **Clair and the Dragon's Den, blind: `mallow` won the Rising Badge on the first try, no losses** (28 min; 1:08 on the game's clock; `ecab1ebb8`; prepared team 50-53). It guessed Dragons from Ice Beam lying unused in the TM case, taught it to Piloswine, and the Gym guide confirmed it.
  - Clair was "properly hard": three fainted, about eight Hyper Potions, Milotic the longest. Her Gym's and the Den's Trainers were easy.
  - "The withheld badge was the best surprise": Clair's refusal, the shrine quiz, the elder's threat to tell Lance.
  - Dull: finding the Gym (which gap in the ledges leads up), and the Den's lake with nothing to show where the shrine is.
  - It went to Professor Elm by its own guess; he gave the whole way to the League.
  - **Small fault of the game, reproduced:** a surfer could land behind the Gym's roof, unseen, and seem frozen (`game-faults/blackthorn-gym-roof/`). Fixed in `d666c51dc`; rechecked. `mallow/end/`.
- **`heath` goes on in the Masters League on `7f6b459b1`,** its save moved over, as a planned experiment: its own preparation, then Misty again, at most three more losses.
- **The Reclamation with only those four, settled: `teasel` lost its last two tries too** (second part, clock 13 -> 26; 0:46 on the game's clock in all; `9d16f6282`). Four tries by two players, four losses, and Max's Lapras was never beaten; best, about a third of its HP left. `teasel/end-2/`.
  - **What this shows:** the starter is not needed, but a team needs an answer to Lapras 70. Won: with Typhlosion, without Typhlosion but with Ampharos. Lost: without both. Not tested: a Grass or strong Fighting attack in Ampharos's place.
  - "LAPRAS looked over at DEBUG...": it understood that the old team remembers its trainer.
  - It thought it was shut in ("no way to a shop seen"; Fly does not work there). **It was not: the supervisor walked from where a loss puts the player to the shop in Mahogany Town**, by B2F, B3F's far side and B1F (`supervisor-tools/hideout-way-out.py`: 93 steps, two weak grunts on the way in this start). A normal player has walked in that way; the test start skips it. So a player who cannot beat Max can leave, train and come back.
- **`dill` goes on from Whitney on `7f6b459b1`,** its save moved over in the same way, to the next badge. Its team: the start's three (Quilava, Pidgeotto, Flaaffy) and a Drowzee it caught.
- **Across the sea, blind: `tansy` fetched the medicine, beat Chuck, and then got lost in the lighthouse with it** (third part, clock 56 -> 96; 5:04 on the game's clock; a build of 10:52 UTC, **before** the floor numbers of `9d16f6282`). Losses: Youngster Owen (33-35), Chuck once, a swimmer's Gyarados. Typhlosion 42, Krabby 30, Flaaffy 28, Pidgeotto 26.
  - **It solved "nobody can learn Surf" by itself in about 8 min:** an old fisherman's Good Rod, a level 30 Krabby on the first cast. It found the house by chance, and knew from other Pokemon games that Krabby can learn Surf.
  - Good: dropping down the lighthouse's holes; Strength "paying off" at Chuck's boulders; the way out, "quick and pleasantly open", 2 min.
  - Dull: the way back, about 10 min with one loss and one spell lost among the rocks of Route 41.
  - The lighthouse on the old build: "identical floor layouts, couldn't tell which floor I was on". It asked for floor numbers, which the game now has.
  - **Next, a direct test of that change:** the supervisor saved the game inside the old build, loaded it in `7f6b459b1` (same place, party, money, badges), and a fresh player goes on from the third floor, not told about the numbers. `tansy/end-3/`.
- **`bramble` goes on the same way** on `7f6b459b1`, from the Mahogany base to the seventh badge and beyond, with the start's four and the red Gyarados it caught.
- **The Reclamation with only Gyarados, Piloswine, Sudowoodo and Noctowl, again: `teasel` also lost to Max's Lapras alone** (first try, 13 min; `9d16f6282`). None of his Pokemon fainted. Lapras 70 has Surf, Ice Beam, Thunderbolt, Confuse Ray and Water Absorb; Max switched it out while it slept, and healed it. All five Revives were spent.
  - So two of two players lost with these four, while `cypress` won on the first try with the same four **and Ampharos**. An Electric attack against Lapras looks like the difference (concluded, not tested).
  - It could not finish losing: the rule forbade the last two Pokemon. That was the supervisor's rule, not a fault of the game. A fresh player goes on with two more tries. `teasel/end/`.
- **`clover`, fifth part, blind: beat Gold, then lost three times in a row to Will** (clock 81 -> 103; 4:51 on the game's clock since Route 45). Typhlosion 58, Ampharos 55, Poliwrath 52, Pidgeot 51, Piloswine 50 against 54-57. Twice only Espeon was left; the second loss was "bad play on my part" (Jynx's sleep, not cured).
  - It felt "only barely" ready: "most of my attacks were weak" (Flame Wheel, Take Down, Strength). It wanted more TMs, or somebody at the Plateau who teaches moves.
  - "After a loss the walk back to Will is short, which worked well."
  - **The same story as `tide`, `wren` and `laurel`:** three teams at 41-57 that each lost three in a row to Will on their first visit. (`clover`'s five are the ones the Blackthorn start supplies.) Louie has seen this and decided to keep the levels.
  - Checked: "Full Heal won't have any effect" was the cursor on healthy Piloswine. No fault. `clover/end-5/`.
  - **Next, a planned experiment:** a fresh player prepares this team its own way for up to 40 min, with the route-finder's controls (so assisted from here), then challenges the League again, eight losses at most.
- **The Bug-Catching Contest and the Game Corner, blind: `myrtle` had a good day off** (22 min; 1:16 on the game's clock; `9d16f6282`; no losses). It came third with 457 points, six behind second, and "wanted another go". It kept a Pinsir, "worth far more to me than the berry", and bought an Abra with coins.
  - It wanted both Pokemon's levels or a rough score when asked "Switch it for PINSIR?", and a shorter speech on a second entry.
  - The three counters at the Game Corner look alike.
  - **Small fault of the game, confirmed in the files:** the coin clerk in Goldenrod said "Welcome to ROCKET GAME CORNER!" (`game-faults/goldenrod-coin-clerk/`). Fixed in `7f6b459b1`; rechecked. `myrtle/end/`.
- **The Ruins of Alph, blind: `yew` found them and all four panels, and solved none** (13 min; 0:24 on the game's clock; `9d16f6282`; one loss, to Psychic Nathan's Girafarig 30). A sign on Route 36 got it there. "Properly curious": the odd presence and the 26 Unown. It could not make out the carvings well enough on a small screenshot; a person may well.
  - **Then the supervisor solved all four in the emulator: they all work, with their hidden walls, item rooms and word rooms** (`game-faults/ruins-of-alph/`). The release notes' draft says only one of four works and the inner rooms are not built. Only Ho-Oh's trigger is unchecked. Sent to the development session, which corrected the documents in `ecab1ebb8`. `yew/end/`.
- **Sprout Tower, blind: `ginger` reached the Elder and came out in 11 min, no losses** (0:26 on the game's clock; `9d16f6282`). Cyndaquil 12 became Quilava 17. Worth it: "FLASH, an evolution and five levels for about ten minutes". `aster` had given the tower up after about 3 min, so one of two players got through.
  - Best: the Elder scolding Silver. Dull: every Trainer has only Bellsprout, levels 6 to 10, and Ember beats each in one hit; other starters will find it harder.
  - It met no ghost and asked for one. There are some: Gastly are 29% of wild Pokemon on 2F and 3F (from the game's files); it met only three wild ones, all Rattata.
  - Coming down it took 1F for 2F: "a floor number" once more. `ginger/end/`.
- **The Reclamation without Typhlosion, blind: `cypress` beat Max on the first try** (12 min; 0:23 on the game's clock; `9d16f6282`). Ampharos 61, Gyarados 60, Piloswine 59, Sudowoodo 58, Noctowl 57; Typhlosion was never sent out. Two fainted at the end; one Full Restore and one Revive used.
  - Noctowl's Hypnosis on Snorlax "won the fight's hardest stretch"; Piloswine came in for free on Nidoking's Thunderbolt.
  - **So the starter is not needed.** `linden` won with Typhlosion, Sudowoodo and Noctowl, `cypress` without Typhlosion; only `sorbus`, without Typhlosion and Ampharos, lost, on one try with mistakes of its own. `teasel` now gets the same four, with up to three tries: a planned experiment.
  - It understood the story: Max revived Team Rocket to win Giovanni back, and Giovanni "is settling a debt". "DRAGONITE's hesitation was a lovely touch."
  - The warp pads give no hint of where they lead; it cost a minute or two. Lapras gave no Exp. the second time it fainted, after Max's Revive: FireRed's own rule gives Exp. once per foe (`givenExpMons`). `cypress/end/`.
- **The Lake of Rage and the Mahogany base, blind: `bramble` settled the trouble without a loss** (clock 10 -> 54; 2:35 on the game's clock since Olivine; its own build). Gyarados 43, Typhlosion 42, Ampharos 41, Pidgeot 38, Poliwhirl 38.
  - **The red Gyarados was the best part,** caught with a plain Ball, Typhlosion fainted and Ampharos on 1 HP: "Keep the red GYARADOS and LANCE sequence as it is." The tag battle beside Lance was won narrowly.
  - Dull: the trap floor's Voltorb and Geodude ("cut them, or make them happen less often") and warp panels that look alike. About 25 of its 44 min went by in the base before Giovanni's office.
  - It wanted to be told that two passwords are needed. The game says so three times (Lance, a Grunt, and the door's second line, which it did not read), so nothing to change.
  - It noticed a research note about the "original TRAINER" and guessed that it is about the stolen team: the thread works. Paused here. `bramble/end-2/`.
- **The road to Azalea, blind: `aster` settled the Slowpoke Well** (clock 14 -> 41; 1:59 on the game's clock since Violet City; `5b58ebea9`). Quilava 20, Mareep 13, Pidgey 9, Togepi. Two losses: a Trainer on Route 33 met with a poisoned Quilava, and Max, a loss the story plans.
  - **Max's battle works as meant.** Facing its own old Charizard, Blaze 74, "felt like the high point". The first Dragon Claw did only 5 damage, and it wondered whether Blaze was holding back.
  - Dull: the Fisher's row of Magikarp, wild Geodude and Zubat, and the whole of Union Cave again after the loss. It wanted an Antidote or a place to rest by the cave's south end.
  - Kurt, the nurse and Gold each gave a clear goal. After Kurt's thanks nobody named the next one; it worked out Bugsy's Gym by itself.
  - Paused here: full journeys are over their share of the time. `aster/end-2/`.
- **`clover`, fourth part: out of the upper floor with the supervisor's exact steps, lost once to Gold, then stuck on the lower floor on the way back** (clock 56 -> 81; 3:18 on the game's clock; its own build). Typhlosion 57, Ampharos 53, Poliwrath 52, Pidgeot 51, Piloswine 50 against Gold's six at 54-57.
  - Gold's first Pokemon, Umbreon, wore the team down with poison, Moonlight and Leftovers; `clover` had no Revive, so Ampharos sat out. It then bought 8 Revives and 20 Hyper Potions.
  - **The loss sent it back to Blackthorn,** the last Center it had used: about 10 min overland and the cave again. A woman on Route 26 heals the party, but her house is not a place you wake up in. Idea for after the release: make it one.
  - It did not find the first ladder again. The supervisor walked the way from there and from the entrance (`supervisor-tools/victory-road-entrance.py`), and gave it to a fresh player: an intervention, so the cave's route no longer counts; the battles do.
  - **Gold in Victory Road, three teams: `wren` won on the third try, `laurel` lost three times in a row, `clover` has lost once.** `clover/end-4/`.
- **Violet City, blind: `aster` beat Falkner on the first try** and set out for Azalea Town (14 min; 0:40 on the game's clock; `5b58ebea9`). Cyndaquil 12 became Quilava 16; Pidgey stayed at 9. A close fight: Quilava came down to 3 HP and all five Potions went.
  - The Gym guide says only that Grass is weak against Flying, so it saw no reason to catch anything. Naming a type that does well would help a newcomer.
  - After the badge nobody named a place, but a sign and then Gold did: "Azalea Town, to the south", where people in black were seen.
  - It gave up on Sprout Tower: the ladders kept leading into walled-off pockets. `aster/end/`.
- **The Radio Tower, settled: `fennel`'s next player won the rematch and cleared the tower** (clock 52 -> 63; 3:13 on the game's clock since Pryce's Gym). Typhlosion 54, Ampharos 46, Pidgeot 44, Poliwrath 43, no shopping, two fainted: "a good difficulty".
  - It understood what comes next: the Clear Bell and the Tin Tower first, the Silver Wing and the Whirl Islands as "a second, optional lead".
  - It had lost its way again on the climb: about 4 of 11 min. "A floor number on screen would help." The Radio Tower's maps already have their floor numbers (1 to 5), but `show_map_name` is off, so the game never shows them. Suggested with the other floor numbers.
  - Two players' journals (`laurel`, `fennel`) call the last Executive "Max": his first speech names Max, and the battle calls him only "EXECUTIVE". `fennel/end-3/`.
- **The Radio Tower, blind: `fennel` freed the Director and lost once to the last Rocket Executive on 5F** (clock 11 -> 52; 2:48 on the game's clock since Pryce's Gym; `9089387ed`). It stopped for lack of time, healed, in the Pokemon Center; a fresh player goes on.
  - Exciting: the false Director, Silver's ambush, the Keycard shortcut, the last Executive. Dull: the many one-move Grunt battles in the basement, about a third of which it would cut, and walking the shutter maze again.
  - **Shutters, third blind player:** through in about 5 min, but with the order 3, 2, 1 from memory of the older games, not from the screen. All three blind players say they cannot see what a switch moves. One solved it from the game's hints, one from memory, one not at all. Idea for after the release: a sound, or show the shutter moving.
  - It lost time finding the tower and the Underground: nobody in town says where they are. After the Keycard, nothing shows which shutter opened.
  - Why it lost: Typhlosion was already down to a Wobbuffet's Destiny Bond, and the Executive's Nidoking beat the rest. (Its journal calls this foe Max, and so did an earlier version of this file. He is a nameless Executive; Max watches.) `fennel/end-2/`.
- **Goldenrod and Whitney, blind, with the start's three and one it caught: `dill` won the Plain Badge on the third try** (40 min; 2:03 on the game's clock; `e86f04621`; Quilava 24, Pidgeotto 22, Flaaffy 20, Drowzee 20, caught on Route 34).
  - "Hard, and the fun kind of hard: each loss pointed to a specific fix." It lost first to running out of Brick Break, then to Attract. It won by selling its Nugget for a second Brick Break, for Flaaffy, which is female and immune to Attract, with paralysis and Sand-Attack.
  - The Gym guide's "Fighting types" led it to Brick Break (3,000) on the Department Store's 5F: it needed no new Pokemon.
  - **Whitney: four of four players have won,** on tries 7, 2, 2 and 3. Still no change recommended.
  - "By far the worst part": the Gym's maze, whose blocking edges it could not tell from floor. After the win it wanted a hint that you must step back before Whitney gives the badge.
  - **Small fault of the game, confirmed in the code:** the store's elevator says "Now on: 1F" when you walk in from another floor (`game-faults/goldenrod-elevator/`). Harmless, and fixed in `5b58ebea9`; rechecked. `dill/end/`.
- **The Reclamation without Typhlosion and Ampharos, blind: `sorbus` lost to Max's first Pokemon alone** (11 min; 0:13 on the game's clock; `e86f04621`; Gyarados 60, Piloswine 59, Sudowoodo 58, Noctowl 57). Lapras 70 still had about half its HP.
  - Lapras's Water Absorb wasted most of Gyarados's moves; Surf, Ice Beam, Thunderbolt and Confuse Ray hit all four; Hypnosis never landed. It used all five Full Restores by mistake, with the bag's cursor on the wrong item.
  - It paused in the battle, at the rule's limit: a real player would have sent out the other two. One try, so not proof that these four cannot win.
  - **Pattern so far:** the two supplied teams without Ampharos (`linden`'s three, twice, and these four) all fell to Lapras; the supplied teams with Ampharos beat Max. `wren` won without an Electric type, at about 70. For #82. `sorbus/end/`.
- **`clover`, third part: still stuck in Johto's Victory Road, because the supervisor's hint was poor** (clock 46 -> 56; 2:19 on the game's clock). "Go down about five tiles, then all the way east" left out the step up through a gap in the rocks at (6,39) to (6,37). Following it leads to the ledge that stopped the player. This run says nothing about the cave's difficulty.
  - **The way is open:** the supervisor walked it from `clover`'s own save (`clover/route-check/walk.png`): (6,39), up to (6,37), (11,37), (11,41), (14,41), (14,43), (19,43), (19,38), (14,38), and up the ladder at (14,32) to the last floor. The last stretch, from (14,18) to the approach to the exit at (14,10), was walked later too.
  - 18 more wild battles in 10 min, all run from: "testing one tile at a time was slow". `clover/end-3/`.
- **New Bark Town to the League, blind: `clover`'s next player reached Johto's Victory Road and got stuck on its upper floor** (clock 7 -> 46; 2:08 on the game's clock from Blackthorn; `39412083d`; no team losses).
  - Good: Elm names the whole way to the League; the healer's house on Route 26; Trainers "a real challenge" (Tessa, Vince, the "steel, sea and fire" team).
  - It found by itself, after about 3 min, that Tohjo Falls needs WATERFALL, and that it owned it untaught.
  - Victory Road was "tiring, with constant wild battles on top of confusing ledges": about 37 by its own estimate, all run from.
  - **Not trapped** (`supervisor-tools/victory-road.py`): from its place at (1,34) the exit to Indigo Plateau is 70 steps: south to (2,39), east past (11,41) and (19,43), up the ladder at (14,32), then north. It meant to try north next, which is the wrong way.
  - **Johto's Victory Road has cave rate 13; Kanto's three floors have 7.** It is one of the 22 maps in the proposed change.
  - It did not feel ready for the Elite Four, with five Pokemon at 50-57. `clover/end-2/`.
- **Pryce's Gym, blind: `fennel` won the Glacier Badge on the first try in 11 min, no losses** (0:25 on the game's clock; `9089387ed`; prepared team 43-46 against 42-45). "Moderate", his Piloswine the hardest. The ice floor took about 5 min, mostly by trial.
  - **The next goal came by itself:** outside, every radio in town announces that Team Rocket has the Radio Tower. "The broadcast was clear, and it arrived without my having to look for it." The opposite of Olivine after Jasmine. No change suggested. `fennel/end/`.
- **Mt. Mortar, blind, `thorn`'s next player with a hint to look east: reached Mahogany Town on foot, but never found Kiyo** (clock 10 -> 39; 1:41 on the game's clock). Two losses, to Hank and to Hiker Benjamin on Route 42; Hank fell on the second try.
  - Good: Hank's challenge and the boulder moving "felt like a real reward"; Trainers "fair and sometimes tense". Dull: about 60 wild battles by its own estimate, nearly all run from, "while I was trying to learn the maze".
  - **Kiyo can be reached** (`supervisor-tools/mortar2.py`): 104 steps from the west mouth once the boulder is gone. From Rena, at (25,37), the way is west along her row to (21,37), then north to (20,33), (14,32) and the hall. Her "Take the long way round" was the clue it followed, but it did not say which way.
  - Suggested: an FAQ entry, or "west" in Rena's line. Kiyo is a side story, so nothing is locked. `thorn/end-2/`.
- **Jasmine's Gym, blind: `bramble` won the Mineral Badge on the first try with no items** (10 min; 0:20 on the game's clock; `39412083d`; prepared team 37-40 against 39-42). Easy: it had a strong answer to each of her five.
  - **Nothing near Olivine says where to go next.** Jasmine says only "good luck…"; the Gym guide, the Center, the Café, the port and Route 39 gave no lead. It flew to Ecruteak from memory of the older games and heard about the Lake of Rage in the Center there. Checked in the text files: no line in Olivine, Cianwood or on Routes 38 and 39 names Mahogany, the lake or a Gyarados. `wren` heard of the lake earlier, in Ecruteak.
  - Suggested, not made: one line from the Gym guide after the battle, naming the Lake of Rage or Mahogany. `bramble/end/`.
- **Route 45, blind: `clover` walked from Blackthorn to New Bark Town in 7 min, no losses** (0:19 on the game's clock; `39412083d`; prepared team 50-53). "The best part": rock walls and one-way ledges that make you feel for the way down, with items worth the detours. Trainers were easy at 44-50. Six wild battles, fewer than in any cave. It would walk it again once, then fly. No change suggested. `clover/end/`. A fresh player continues towards the League.
- **Mt. Mortar, blind: `thorn` stopped after 10 min believing water closed the way** (0:20 on the game's clock; `39412083d`; no losses). It met Goro and Daiki, "good fights with a clear personality", then ran out of places to try. It never found Kiyo.
  - Checked on the maps (`supervisor-tools/mortar.py`): the way from the west mouth to the east one is open on foot, 62 steps. It crosses the lower part of the inside cave from (11,47) to (29,47). Kiyo's hall opens on foot once Hank has moved his boulder.
  - 12 wild battles, 11 of them run from: "a nuisance", mostly while retracing its steps. It could not tell floor from rock tops.
  - Clue it wanted: how to get "deep inside". `thorn/end/`.
- **The Dark Cave, blind: `willow` stopped after 4 min, sure it was shut in at the Route 31 entrance.** It was not (`39412083d`). Two steps above the door, at (4,13), the rocks on the right have a gap; the supervisor walked through it to (5,10). `willow` turned towards the gap but never stepped into it: a short press only turns the character. Not a fault of the map.
  - It saw a visible item and water "just out of reach" as a good hook. A man outside says the cave needs light, but it is lit, as built: a small mismatch.
  - **Intervention:** its next player is told about the gap, that `walk` steps where a short press turns, and how to start SURF. The lake here has never been crossed in play (`docs/johto-status.md`). `willow/end/`.
  - **With that hint, `willow`'s next player crossed the cave to Route 46** (clock 4 -> 14; 0:19 on the game's clock; no losses). First time in play: surfing the lake both ways, all but one of the ROCK SMASH steps, the Blackthorn side and the Route 46 exit. Items: Potion, Dire Hit, Full Heal; the ones past the ledges were left.
    - Fun: the far opening across the water, rocks that open new paths, "coming out on a different route". Dull: about 20 wild battles, all run from, each of which "broke my sense of where I was". It wanted a Repel.
    - Surprise: a wild Graveler at 48 on the Blackthorn side against its 35. As built (Route 45's levels); it ran away safely. `willow/end-2/`.
- **Azalea Town, blind: `robin` won the Hive Badge in 12 min** (0:41 on the game's clock; `61ea357f5`; Quilava 21, Pidgeotto 18, Mareep 16). It understood the story: the missing Slowpoke, Kurt's request, Gold's news of a stolen Charizard, then Max and Blaze, who beat it as intended.
  - "Your old team doesn't even hold back for you" was "the strongest moment", and it cares about its lost team more than at the start. (`wren` met the other end of that thread: "They held back. For you.")
  - Small: it wanted a place name for the well; a Gym Trainer's "You saved all the SLOWPOKE?" sounded like a victory just after Max had left with the tails. No change suggested. `robin/end/`.
- **Morty's Gym, blind: `wicket` won the Fog Badge on the first try in 11 min** (0:31 on the game's clock; `61ea357f5`; Quilava 32, Pidgeotto 28, Flaaffy 27, four Super Potions). The battle was "tense but fair": sleep made it switch and heal. It solved the invisible floor in about 5 min by trial, with the Trainers as landmarks: fun at first, then repetitive, since each mistake means walking the known way again. As in Crystal; no change suggested (#85). `wicket/end/`.
- **How the Masters League begins, blind: `heath` understood it "without any guessing"** and beat Brock in 19 min (0:58 on the game's clock; `61ea357f5`; prepared team 57-64). Gold gives the errand outside the house, Lance the rules, Brock the count ("one of us eight"). It looks forward to the rest: the Leaders admitting they had held back is "a good hook".
  - Lost once to Brock, going from Roxanne to him without healing. It says his battle followed at once; the script shows that he waits to be spoken to, so a player can leave and heal. Won the second try with one Pokemon standing: "a real fight".
  - Long: about 40 text boxes at the ceremony before it could move. No bug seen. `heath/end/`.
  - Player's slip, reported by itself: it opened CHEATS by mistake and turned NO DAMAGE on and off again, with no battle between.
- **The Tin Tower's Suicune story, blind: `quail` finished it in 9 min, no losses** (0:23 on the game's clock; `61ea357f5`). It understood the story, and called the Clear Bell letting it pass "a nice payoff" and the Wise Trio "a real trial".
  - **Suicune fainted to one Thunder Punch before it could throw a ball.** By FireRed's damage formula an ordinary hit takes about half of Suicune's HP and a critical hit takes all of it; the message itself was not seen. Beaten, Suicune is gone for good, as in Crystal and as `docs/johto-status.md` says; Ho-Oh, by contrast, comes back. Not a fault. Suggested for the FAQ: save first, because this is the only chance.
  - Small: a sage says "ninetier"; the Wise Trio's room has "nine-tier". `quail/end/`.
- **Calmer caves, tested: `sable` repeated `heron`'s Whirl Islands assignment with cave rate 7** (blind, trial build, 24 min, 0:56 on the game's clock, no losses). It did not find Lugia either.
  - Wild battles in the caves, counted by hand: 34 for `heron` at 13, 22 for `sable` at 7, over similar times but not the same route. At sea: 14 and 16, same build of the sea.
  - It still called the caves "a chore", with the interruptions as the main reason and walls it could not read as the other. So fewer battles help, but do not make the search easy.
  - **Correction: the rate is not battles per 100 steps, and 13 is not "twice as many battles" as 7.** The game waits about eight steps after each battle and then raises the chance at every step. Simulated from `game/src/wild_encounter.c` (`supervisor-tools/cave-steps.md`): 14 steps between battles at 13, 21 at 7, 23 at 6. So 13 to 7 means about a third fewer battles, and the sea's 13 to 6 about 40% fewer, not half.
  - **Recommended, for Louie to decide:** 13 to 7. A modest gain, equal to FireRed's own caves; four players complained about these caves. Cost to training: about 7 more steps for each battle. `sable/end/`.
- **The Magnet Train, blind: `plover` made the round trip in 9 min, no losses** (0:17 on the game's clock; `61ea357f5`). The ride "felt like a real trip without dragging"; Copycat's house was its favourite stop. It took 4 min to find Goldenrod's station because it did not read the sign beside the start; at Saffron the station has a sign too. No change suggested. `plover/end/`.
- **Two more trial builds, not in the game** (`supervisor-tools/trial-*.md`): `lark` has the sage's golden-edge line and floor numbers; `sable` repeats `heron`'s Whirl Islands assignment, word for word, with 22 Johto cave maps at rate 7 in place of 13.
- **The Lighthouse's floor holes** confused both players, and the route-finder walks into them. Both got through.
- **Morty's Gym:** `wren` and `laurel` both crossed the invisible floor by falling through it, and both looked for Morty in the Burned Tower from memory of the Johto games, not from a clue. `laurel` read that he was "absent"; in the town's text several people talk about the tower, one missing a daughter there, but none names Morty with it. A person new to Johto should try this; two players both got there quickly, so no change is asked for.
- **The two teams were mixed without prompting.** Asked only to choose six from every Pokemon it owned, `tide` took Blaze and Snorlax because they "held back" for it, and kept Poliwrath and Ampharos because they carried Johto. Those two were its highest-levelled and its longest-serving; both came with the supplied Blackthorn save, and it left all four it had caught.
- **The Masters League was its favourite part:** "The Leaders' new teams with legendaries felt like real fights." It knew where to go for Oak's, Lance's and Blue's clues.
- **Not faults of the game, checked:** `tide` found Viridian's old man blocking the road, Blaine's Gym locked with no clue to the key, and Surge's switches unsolved. The ready-made starts give the Kanto badges without those three steps. In `river`'s New Game save the old man and the switches are done; the key follows the same rule, which I read in the script. `wren`, from the Summons start, will meet the same three.
- **A mostly home-made team went through the Johto League and the Reclamation** (`tide`). Four of its six were caught in Johto. It understood each step from the game: Lance named Max's hiding place, a grunt hinted at the secret switch.
  - The hideout's research note, that the stolen Pokemon act strangely "in the presence of the original TRAINER", prepared it for Snorlax and Blaze holding back: "the best moment of the session".
  - The levels fit poorly because it had overtrained: its Poliwrath was 86, Max's team 66-74. The hideout's grunts were dull for the same reason.
  - Max's shut office door says nothing when you press A on it. A line there would help.
  - Checked by the supervisor on a copy: Blaze, Lapras, Snorlax, Jolteon, Nidoking and Dragonite are all in box 1.
- **The Reclamation with a full party landed.** `linden` called it "far better" than its two three-Pokemon tries. Blaze's recall was "the high point": "BLAZE remembers who it fights for!", then Max: "Useless! Get back here, BLAZE!". It said "They held back. For you." made the win "feel earned by them as well as by me".
  - It saw Dragonite, Snorlax, Lapras and Blaze hesitate. Blaze also attacked, with Earthquake: the first time in three winning battles.
  - It retold the ending correctly, Giovanni's debt included. Its six: Blaze, Lapras, Snorlax, Jolteon, Dragonite, Typhlosion; it regretted leaving Nidoking. All three winners would keep Blaze and mix the two teams.
  - Wanted: the "LAPRAS is back" line to stay longer, to know whether a recalled Blaze returns, and a party cursor that differs from a fainted box.
  - So the trio was the problem, not the battle. Two of the three were weak to the first Pokemon's Surf. This was its third try, so it also knew Lapras by then.
- **`linden` noticed the hesitation without being told:** "LAPRAS looked over at DEBUG..." and no attack, several times in its second battle. It called this the best moment and wanted to know whether something it does causes it.
- Typhlosion and Sudowoodo are both weak to Lapras's Surf, so this trio is a poor match for Max's first Pokemon. `maple`'s trio (Ampharos, Gyarados, Piloswine) won on its third try.
- **Correction to every time in this file: "active min" is not a person's playing time.** It is how long the player program ran, and the emulator runs many times faster than a real console. The game's own clock (`supervisor-tools/playtime.log`, which agrees with the frame counter within half an hour) reads:

  | Save | "Active min" shown | Game's own clock |
  |---|---|---|
  | `river/end-7`, New Game to six Kanto badges | 108 | 9:31 |
  | `wren/end-13`, Summons to seven Johto badges and the Radio Tower's last boss | 157 | 11:36 |
  | `tide/champion`, Blackthorn to Champion | 96 | 15:56 |
  | `sedge/end-2`, Blackthorn to Dori | 47 | 5:24 |
  | `cedar`, stopped at the shutters | 24 | 1:45 |
  | `yarrow/end`, Radio Tower to the Director | 26 | 2:01 |
  | `alder`, Ice Path | 18 | 0:50 |
  | `linden/end-3`, three battles with Max | 28 | 0:21 |

  The minutes still say how the testing effort was shared out. They must not be read as how long a part of the game takes.
- **So `tide`'s "16 min" of preparation was about 3.5 hours of play**, and it trained twice more: its training commands add up to 8.4 of its 16 hours. The League win shows it can be done with a team mostly caught in Johto, not that it is comfortable.
- **The climb already steepens at Clair.** The leaders' best Pokemon go 45 (Pryce), 53 (Clair), 57 (Will). The two journeys from the Summons reached her with teams of 30-46 (`wren`, won first try with one Pokemon standing) and 33-47 (`laurel`, five losses, then a win with 34-48 that it called "close and partly lucky": her Gyarados was frozen once, then paralyzed). `laurel` found a plan and enjoyed the last fight; the dull part was selling items for potions. Two players; no change recommended for her yet.
- **All three home-made teams were stopped at the start of the League.** `tide` lost three times in a row to Will and needed about 8 hours of training; `sedge` lost to him four times in six runs and never beat Dori; `wren`, raised through all of Johto, lost three times in a row. Only `wren` answers for a natural team, and running from wild Pokemon kept its levels down.
- **`wren` then prepared for about two hours of the game's clock and lost three more times.** What it called fun: the unbeaten Trainers in Victory Road. Dull: walking for wild Pokemon, with Golbat's Confuse Ray. It is out of money and knows of no unbeaten Trainers, so only wild Pokemon are left to train on.
- **Levels compared** (`game/src/data/trainer_parties.h`, `22e8195b0` and later):

  | Step | Johto | Kanto's first League |
  |---|---|---|
  | Eighth Gym | Clair 50-53 | Giovanni 42-50 |
  | First | Will 54-57 | Lorelei 51-54 |
  | Second | Dori 55-58 | Bruno 51-56 |
  | Third | Andrew 56-59 | Agatha 53-58 |
  | Fourth | Karen 57-60 | Lance 54-60 |
  | Champion | Silver 59-63 | 57-63 |

  The end matches Kanto; the start is about three levels higher. Suggested, for Louie to decide: give Johto's four the levels of Kanto's four and leave Silver as he is. Not tested.
- **Kanto's League was clearly easier at its start.** `river` walked in with Zapdos 53, Blastoise 48, Kadabra 38, Snorlax 32, Fearow 28, Diglett 21 (average 37) and beat all four on its first run. `wren` first met Will with an average of 46 and lost to him six times. One player each, with different teams; both had a legendary bird.
  Later `river` lost there seven more times (Lorelei 1, Lance 3, Agatha 3) with two strong Pokemon and four weak ones. So Kanto's League is not easy either: the clear difference is only at the first door, where `river` won seven of eight fights with Lorelei and `wren` none of six with Will.
  It then trained two more Pokemon to 45, bought nine Full Restores and won on its next run.
- **Levels are not the only difference.** All five of Will's Pokemon and all five of Dori's hold an item (Leftovers, Lum Berry, Quick Claw, type boosters), and four of Will's know Calm Mind or Lovely Kiss as well as strong attacks. Lorelei and Bruno have one held item each. So lower levels may not be enough by themselves: test before changing the game.
- **Gold in Johto's Victory Road is a wall of his own.** Both natural teams lost to him: `wren` won on the third try, `laurel` has lost all three. His team is 54-57; Gary's before Kanto's Victory Road is 45-53. Each loss costs about 6,000 while money lasts, so a team that loses twice cannot buy potions for the third try. Two players; no change recommended yet.
- **Playing time so far, by the emulator's active minutes:** New Game about 220 (18%), Summons onward about 470 (38%), focused scenarios about 555 (45%). Targets are 10/30/60, so new players go to focused scenarios.
- **After the ending, first players** (`43dd44eb9`): `ember` (blind, Oak's laboratory after the credits), `fern` (blind, outside Goldenrod's Center after the credits), `summit` (assisted, the gate to Mt. Silver). Running. Since 08:55 UTC also `heron` (blind, Whirl Islands) and `badger` (blind, Mahogany's hideout), on the same build: main had moved to `79b733094` with documents only, and other players were using the checkout.
  - **`fern` finished the GS BALL story and caught Celebi** in about 10 min (0:21 on the game's clock), blind, no losses. Every step told it the next one. High point: the forest going dark and the battle. Thin: Kurt says he will "make better BALLS", so it flew back for one and got the same thanks. It knew the story from Crystal, so its finding the way is not a clean test. Hesitated over which house is Kurt's.
  - **`summit` finished Mt. Silver and the story**, first try, no losses, 17 min (1:39 on the game's clock) with the prepared team at 95: Brendan (won with one Pokemon left), May, Silver, then Blue (his Latias fell with its Ampharos on 11 HP). "A worthy end to a long game." Never lost: each rival pointed to the next. Each rival healed it afterwards. Best: the rematches, Deoxys as a surprise, being named Pokemon Master. Dull: running from wild battles.
  - Loose ends it noticed: the old woman's soup has no second line (one line in the script, whatever happens); it saw no way to the Route 28 house (by the map's generator the way is through CUT trees at the mountain's foot). Both as built; the soup line could have a payoff one day.
  - **After the credits, `summit`'s next player lost three times in a row to Oak's last battle** in 5 min, with the prepared team at 95-97 (his: 94-100, no items). Metagross at 10/48 of its bar the first time, then Mew at 35/48 and 31/48. "A very good fight": Oak switching out hurt Pokemon and Mew coming last were the surprises. Dull: hearing the opening speech again on each retry. It wanted a fourth try. `summit/end-2/`.
  - **How it found Oak does not count.** Mum sent it with FireRed's very first line ("PROF. OAK, next door, was looking for you"). That is a gap in the prepared starts: `FLAG_BEAT_RIVAL_IN_OAKS_LAB` is False in `summit`, `ember`, `fern`, `heron` and `wren`, True in `river`, which began from New Game. A real save does not show the line. Whether a player finds this secret battle unprompted is still untested.
  - **`ember` got lost in the Tin Tower and stopped after 24 min** (blind; 0:50 on the game's clock), on 5F, out of ideas. Oak's lead was "very clear" and made the trip "feel worth starting". It lost about 6 min in Saffron looking for the Magnet Train's station, and went back down ladders by mistake: floors look alike, leaps go one way, and it did not know which floor it was on. It asked for floor numbers. `ember/end/`, `ember/shots/ember-182618.png`.
  - **`finch` climbed with floor numbers (trial build, not in the game) and also stopped on 5F, after 16 min** (blind; 0:29 on the game's clock; no losses). It listed the floor name among the things that helped, but it did not get further than `ember`. So floor numbers help a player know where they are; they do not solve the climb. `finch/end/`.
  - **The shared cause: neither could tell which way a gap can be leapt.** `ember` learned it "by trial and error"; `finch` "walked into gaps to find out". The sage says only "in one direction only". Checked on the maps: all 119 gaps a player can reach have a golden edge on the side to leap from, with no exception. The clue is there; nobody points to it.
  - The tower itself is sound: `tools/tests/check_tin_tower.py` finds a way to the roof and back from everywhere. Two of the three ladders from 4F to 5F lead to closed pockets; the north-west one goes on.
  - **`lark` (blind, trial build with floor numbers and a changed sage line) also stopped on 5F, after 17 min** (0:33 on the game's clock, no losses). The line was "Leap only from the side with the golden edge.", but `lark` never spoke to that sage, so **the line is not tested yet**. It called the one-way strips its biggest surprise: "no sign or person said so". It too named the floor banner as a help. `lark/end/`.
  - So three of three blind players stop on 5F, one without floor numbers and two with them. **Next:** a fresh player takes over `lark`'s game and is told the sage's line word for word (intervention).
  - **Told the sage's line word for word, `lark`'s next player did not reach 6F either** (clock 17 -> 29; 0:52 on the game's clock; no losses). The line "half helped": it still could not tell from the screen which side to leap from. "Ladders and floor banners helped most." `lark/end-2/`.
  - It thought it might be trapped on 3F at (11,8). Checked with the project's own route search: not trapped, 4F is 22 steps away, west and then along the top row.
  - **Conclusion:** floor names are the one aid that all three attempts with them called helpful, and FireRed itself numbers floors in Silph Co., the Rocket Hideout and Celadon's Department Store. The evidence does not support changing the sage's line. No aid got a screenshot-only player past 5F, and these players also failed the Ice Path, which Louie finds fine; so this does not show that the tower is too hard for a person. **Recommended:** floor numbers, the map and the sage as they are, and the route in the FAQ. Louie decides.
  - **Trial, not in the game:** the engine already adds a floor number to the place name (as in Silph Co.). All ten Tin Tower maps have it at 0, and the Lighthouse's upper floors do not show the name at all, though `skerry` and others lost their way there too. Setting `floor_number` and `show_map_name` in 15 map files gives "TIN TOWER 5F", "TIN TOWER ROOFTOP", "LIGHTHOUSE 4F" (`supervisor-tools/floor-numbers-trial.png`). `finch` (blind) climbs the Tin Tower on that trial build of `43dd44eb9` now. For Louie to decide.
- **The Whirl Islands, blind: `heron` stopped after 23 min without finding Lugia** (0:50 on the game's clock; about 34 wild fights in the caves and 14 at sea by its own count, no losses). Good: the SILVER WING's text gave a clear goal, and the first island took two minutes. Then "a chore": wild fights every few steps before it could see where it was, floors and rock lines that look alike. `heron/end/`, `heron/shots/heron-184357.png`.
  - The way that `wren` (with the route-finder) took: the **north-east** island, its upper door (17,3), then B1F (35,3) to (25,21), B2F, and surf down to (7,25). The four islands' caves connect, but nothing tells the player which island to choose. Suggested for the FAQ.
  - **Caves have the doubling the sea had.** Twenty-two Johto cave maps have rate 13 (Crystal's 6 times 2.1): the Whirl Islands, Mt. Mortar, Union Cave, Tohjo Falls, Victory Road, Mt. Silver and others. FireRed's own main caves (Mt. Moon, Rock Tunnel, Seafoam Islands, Victory Road, Cerulean Cave) have 5 to 7. `laurel` called the wild fights in Johto's Victory Road constant, `summit` found Mt. Silver's dull. Suggested, for Louie to decide: 13 to 7 in those caves; grass as it is. Not tested.
  - **Out-of-date line, checked in the script:** the old man at (24,9) in Azalea always says "The SLOWPOKE have disappeared from town" (`AzaleaTown_EventScript_Gramps`, no condition), even after the Slowpoke are back. `fern/shots/fern-8867.png`. The charcoal maker's "Come train with us" is only his lasting line, not a fault.
- **Will is the first wall for both naturally built teams.** `laurel` arrived with three members at 57-62 and three at 37-51 and lost 0-3, once with his last Pokemon, Espeon, at about 65%. `wren`, at 50-52, lost 0-6 and then won 5 of 8 at 54-58. `laurel` is paused here.
  - **Money was `laurel`'s dullest part:** it rematched Pokefan Brandon on Route 34 again and again for 1,600 each to afford potions.
  - The Gold battle was its best part, with a sixth Pokemon it had not seen before.
  - **Not a game fault: "ran from ESPEON lv57" on Route 34.** The play tool printed Will's Espeon, the foe of the battle before, because `travel` reads the foe before the new battle has loaded it. The log shows Espeon as the last foe 31 s earlier; Route 34 has none in its lists.
- **Training opened the Johto League's first two doors; Andrew is the next.** `wren` trained 15 min and then 4 more on the player clock, from about 50 to 54-55 and then 55-58, with Weepinbell left at 41. Before: six losses to Will, no win. After: Will beaten 5 times in 8, Dori 3 in 5, Andrew 0 in 3 (its best try left his Tauros under a third). 24:05 on the game's clock. `wren/end-17/`.
  - ADR 0009 expects a team to reach the League at 56-58. At those levels `wren` gets to the third member, so this supports keeping the levels. One player.
  - Fun: the first levels, a found Earthquake TM, Typhlosion sweeping Dori, its weakest Pokemon finishing Venusaur. Dull: the same wild Pokemon after that, and beating Will again each time to reach the later members.
  - A League loss took 6,960, not everything, and left enough for three Revives.
  - **`wren` then won the Johto League: the first team built up naturally from the Summons to do so** (planned experiment, player clock 280 -> 334; one Trainer's journey on one save, `6d1c11cab`). Typhlosion 71, Gyarados 71, Hariyama 70, Ursaring 62, Hypno 59, Lugia 58. Silver fell on the third try. `wren/end-18/`.
  - What changed: Ursaring, caught in Victory Road, in place of Weepinbell; Flamethrower at 60; about 27 min of training on the player clock, in four rounds; six Revives for the last run. In its own words, "levels plus a stock of Revives mattered more than any single team change".
  - **The price: 21 runs, 20 losses** (Will 9, Andrew 5, Dori 3, Silver 2, Karen 1), and about 15 of the 32 hours on the game's clock (first Will battle at about 16.5 h, victory at 31:58). The League took nearly as long as all of Johto before it.
  - It arrived at 41-51 and won at 58-71. ADR 0009 expects 56-58. `tide`, the other winner, had 59-86 on its sixth run, with two supplied Pokemon. `laurel` arrived at 37-62. **No player has yet won at the planned levels.** Louie decided on 23 December to keep the levels; this is reported, not acted on.
- **`wren` finished the story: the first naturally built team from the Summons to the credits on one save** (#82, #102). 32:16 on the game's clock, player clock 341. Played in stages by fresh players with a journal and the route-finder, with the pauses and planned experiments listed above. `wren/end-19/`.
  - **Max fell on the first try, no faint**, to Hariyama 70, Typhlosion 71, Gyarados 71 and Ursaring 62. His stolen team: Lapras 70, Dragonite 66, Nidoking 68, Snorlax 69, Jolteon 68, Blaze 74. Hard: "moderate, and less tense than the League"; four Full Restores used. Two members did not fight.
  - "This was the best part": Blaze on the other side, refusing to attack, "They never stopped being yours", and the quiet ending at home.
  - **Its six for the next adventure: three from each team.** Blaze (Charizard) 74, Dragonite 66 and Jolteon 68 from Kanto; Typhlosion 72, Hariyama 71 and Gyarados 71 from Johto. It kept both starters. The Johto members were level with the old team, which is what Louie wanted the level curve to do. One player.
  - Small, harmless: when the player answers "not yet" to Oak in Mahogany, he says "Finish what you need to here", but he, Lance and Dragonite stand across the only way to the Pokemon Center. Talking to Oak again and saying yes goes on. Idea for after the release. `wren/shots/mahogany-after-max.png`.
- **Decided by Louie, 23 December: the Johto Elite Four keep their levels.** The test of lower levels is not run. The question for the players is now how much preparation it takes: `wren` trains to about 55 and tries again (planned experiment, up to 40 min of training).
- **Interruption:** `river` and `laurel` stopped at 07:08 UTC at the usage limit, not because of the game. Both were resumed in the same games after 08:19 UTC; their clocks were shifted by the pause.
- `tide` met the League with a team of levels 47-57 against Will's 54-57.
- `sedge`, with a quite different team, met the same step: levels 46-53 against Will's 54-57 and Dori's 55. It called the jump steep. Both teams started from the supplied Blackthorn save, so this says little yet about a team raised through all of Johto; `wren` and `laurel` can show that.
- `sedge` reported that losing "takes all your money". It does not: a loss costs 120 times the highest level (`ComputeWhiteOutMoneyLoss`), and its first cost 6,360 of 50,236. It then spent 32,800 on healing, and later 12,000, and had nothing left after its fourth loss.
- Its best moment was beating Will with Wobbuffet's Mirror Coat on Espeon. Dull: Victory Road's wild battles, which gave little experience for the damage, and sleep from Jynx.
- Withdrawn: Goldenrod Gym is not blocked by a beaten trainer. The route-finder missed the way round (`tool-faults/goto-goldenrod-gym/`).
- `laurel` and `briar` also met a beaten Gym trainer standing in the one-tile corridor there. Both left the Gym and came back, which resets it, and did not find the west side. It cost them little.
- The machine restarted at 03:11 UTC with six players running. Nothing was lost (`*/cut-*`); all six resumed from the same frame about a minute later.
- The route-finder also reached the B1F ladder from `poplar`'s last position. **Ice Path so far: five blind players, 78 active minutes, none through.** Four tried the first floor (one with advice), one the second.
- **Decided: Ice Path stays as it is.** Louie, sent a playtest ROM of `23c45f4f` that opens in Mahogany, wrote: "Ice path looks fine to me". No more players will be sent there for this question; `osier`'s check of the FAQ hint: Mahogany and Route 44 were clear, nothing misled it, and two things were missing: the way from the entrance to the big sheet, and how to recognise the gap. The shortest way is in `osier/supervisor-check/route.log`.

---

# Third wave, 2026-12-23

Louie started these alongside `river`'s full Kanto journey. All are blind. `larch`, `maple` and `sorrel` play `b429df5f` from debug starts; `river` stays on `6d1c11ca`.

| Session | Start -> goal | Result so far |
|---|---|---|
| `larch` | `reclamation`, full party (57-64) -> the ending | Beat Max first try, 1 Revive used, saw the whole ending. With the route out as a hint: home to Pallet Town, credits, CONTINUE, then built its six at Viridian's PC. 23 min in all |
| `maple` | Same, but only Ampharos, Gyarados and Piloswine | Beat Max on the third try, 5 Hyper Potions, only Gyarados fainted; 19 min in all. First try: no items used. Second: beat four, lost to a revived Lapras with Blaze still unseen |
| `sorrel` | `icepath`, Mahogany -> next new town | Out of ideas in Ice Path 1F after 12 min, 0 losses |
| `river` | Boulder Badge save -> next badge | Out of ideas in Mt. Moon 1F after 22 min, 0 losses: Wartortle Lv19, Spearow Lv6. No help given |

- **The stolen team's refusals happen, but fast players miss them.** `larch` and `maple` did not mention any at first. The supervisor replayed their exact inputs and read the battle text: Nidoking "looked over" once in `maple`'s first battle, and Jolteon, Snorlax, Lapras and Blaze (both of its turns, so it never attacked) refused in `larch`'s. The full text is in `larch/battle-text.log` and `maple/battle-text-1.log`; both replays matched the players' runs frame for frame. Told to read every message, `maple` noticed them unprompted and called it the best moment.
- `larch` thought it was odd that Lapras came back. Max had used a Revive; the message passed unseen.
- `larch` found no way out of the hideout after the ending. **Partly a test artifact:** the debug start skips the walk in, which shows a normal player the way. The supervisor walked a copy as far as B1F: the way is open, by B2F and round through B3F.
- **Blaze has not attacked anyone yet.** In `larch`'s battle it refused both turns; in `maple`'s it refused once and fell to one critical Thunderbolt. Both players named Blaze as the emotional peak; `maple` called its fall "the one flat note". Two battles only.
- Asked which six they would take: `larch` Blaze, Lapras, Snorlax, Dragonite, Typhlosion, Ampharos; `maple` Blaze, Lapras, Snorlax, Ampharos, Piloswine, Typhlosion. Both mix the two teams. `larch` then really did it (`larch/end-3/`), and called leaving its other Johto Pokemon "a fairly hard choice".
- After the credits `larch`'s progress was there under CONTINUE. The "Previously on your quest..." recap showed a hideout room although it had already reached Pallet Town (`larch/recap.png`). Not investigated.
- **Help given to `larch`:** after it paused twice for the exit, the route back to the shop and a warning about the floor traps.
- **Help given to `maple` after its first loss:** a reminder that the bag's items may be used, and to read every battle message.
- `sorrel` wanted a line in Mahogany pointing to the next town, and an exit to aim for in Ice Path.

---

# Second wave, 2026-12-23

Louie started this wave after the first-hour report. `river`, `flint` and `wren` play the build above, `6d1c11ca` (`river` uses its normal game ROM). `hazel`, `birch` and `rowan` play `b429df5f`, where Route 30's sign reads "MR. POKeMON'S HOUSE / UP THE PATH TO THE RIGHT!".

| Session | Start -> goal | Result so far |
|---|---|---|
| `rowan` | Summons, blind -> Mr. Pokemon's house, new sign | Read the sign, took the right-hand path, inside after 12 min, 0 losses |
| `hazel` | Same | Read the sign, took the right-hand path, inside after 14 min, 1 loss (Gold in the lab) |
| `birch` | Same | Inside after 15 min, 1 loss (Gold in the lab). Took the right-hand path but walked past the sign without reading it |
| `flint` | League save, plus one caught Weepinbell -> Silver | Attempt 1 lost to Will, 2 to Karen, 3 to Silver |
| `wren` | Its badge save -> next badge (assisted since Route 30) | Lost twice to Gold at Violet's south exit, paused, prepared its own way and beat him first try; Hive Badge from Bugsy, first try: Quilava Lv22, Bellsprout Lv13. 28 active min |
| `river` | New game in Kanto, blind -> first badge | Boulder Badge from Brock in 17 min, 0 losses: Squirtle Lv14, its only Pokemon |

- The sign readings are checked against the players' screenshots (`rowan/sign/`, `hazel/sign/`, `birch/sign/`). Two of three read the new sign, and both followed it to the house in under 30 seconds. `birch` is no evidence for the sign.
- All three struggled on Route 29's one-way ledges. `rowan` and `birch` also had trouble finding Cherrygrove's narrow north exit.
- `river` corrected its own notes: it recognised FireRed and used its memory of it, so it is not a clue-only run. It lost about 4 minutes finding Viridian Forest's north exit.
- These players' assignment names Mr. Pokemon's house as the stopping point, which `wren` and `moss` were not told. The test covers the fork, not whether players know to look for the house.
- `wren` against Gold (`wren/gold/win.png`): a Lv7 Bellsprout caught on Route 31 and Aerial Ace on Quilava, 2-3 minutes, no grinding. Aerial Ace took about a third of Totodile's HP per hit; Quilava fainted; Bellsprout finished with 3 of 24 HP left. Its third loss of the part, to Max in Slowpoke Well, looks scripted: the story carried on.
- `wren` lost 6-7 minutes in Union Cave, by its own account, and wanted a sign or person pointing to the exit.
- The machine restarted at 01:16 while `wren` played. Nothing was lost (`wren/cut-4/`); it resumed from the same frame.
- `flint`: Weepinbell (level 52) entered against Swampert twice at full HP and was knocked out both times before it moved, by Ice Beam and by Earthquake. The supervisor told `flint` about Swampert and where to catch a Grass-type.
