# The Masters League: plan (agreed 2026-12-17, part 1 built 2026-12-17)

Version 2 (README.md) worked out with the project owner over four rounds of questions. "Agent's" marks numbers and details the owner accepted as recommended; tune them in play-testing.

## The story

1. **Gold's visit.** The first time the player leaves the house after MOM's welcome (VAR_RECLAMATION_SCENE 7), GOLD is outside in PALLET TOWN. He wanted to meet the player in their hometown, but heard on the way of a nationwide announcement from the POKéMON LEAGUE. He goes ahead to the Plateau. A save already past MOM's scene gets him the next time it leaves the house.
2. **The summit**, in front of the INDIGO PLATEAU. LANCE hosts; the eight Leaders, GOLD, BRENDAN and MAY (from the HOENN LEAGUE), SILVER (JOHTO's Champion), LEAF (KANTO's Champion while the player was away, added 2026-12-22) and BLUE attend. GIOVANNI arrives last. BLUE leaves first: he will prove he is the real POKéMON MASTER. Sixteen people at most fit in a scene, the player included: with LEAF the summit is full.
3. **Kanto powers up** as the summit ends; the first trainer met explains. Kanto's League door closes until all eight Leaders are beaten. The Johto League stays open.
4. **The eight Leaders.** Seven in any order, GIOVANNI (back in VIRIDIAN GYM, TEAM ROCKET still finished) last. LANCE, at the Plateau, says who is left.
5. **Three rivals on the way:** GOLD as the second Leader falls, BRENDAN when the player first enters CELADON GYM (the owner, 2026-12-19), MAY as the player first walks up to SAFFRON GYM, the sixth (the owner, 2026-12-19).
6. **The League:** LORELEI, BRUNO, AGATHA, LANCE, then GOLD (above LANCE), who got there just ahead and is Champion. Winning enters the Hall of Fame and opens the road to MT. SILVER.
7. **MT. SILVER:** after Crystal (ROUTE 28, a POKéMON CENTER at the foot, two cave rooms and the summit; the League gate gets its west door). Three trainers carry BLUE's older teams, about six more are strong trainers, then BRENDAN, MAY and SILVER. BLUE is at the top.
8. **The end:** a second Hall of Fame entry, the credits, the title POKéMON MASTER, and the AURORA TICKET (the owner's choice) for DEOXYS on BIRTH ISLAND.

A loss is a normal whiteout; the opponent waits. Afterwards every Leader, the League, BLUE, and BRENDAN, MAY and SILVER on MT. SILVER can be fought again without limit, and the VS SEEKER brings ordinary trainers back at their new levels.

## Levels (strongest Pokémon)

| Stage | Level |
|---|---|
| Ordinary Kanto trainers | 50 near Pallet to the mid-60s on Victory Road |
| Eight Leaders | 73 to 80 |
| GOLD, BRENDAN, MAY in Kanto | 75, 77, 79 |
| Elite Four | 82 to 92 (strongest 86, 88, 90, 92) |
| GOLD, Champion | 94 (above LANCE) |
| Mt. Silver trainers (wild Pokémon 60 to 70) | 85 to 90 |
| BRENDAN, MAY, SILVER there | 91 to 93; 96 to 98 once BLUE is beaten |
| BLUE | 92 to 100 |

**Three levels up** (the owner, 2026-12-26): the eight Leaders were at 70 to 77, but the Champion's rematch and OAK's Send-off already reach 75, so most Leaders were no higher than battles already won. GOLD, BRENDAN and MAY in Kanto (72, 74, 76) and Hoenn's Leaders in the Gyms (63 to 69) and LEAF (75, 82) rose with them.

**EXP** is unchanged. Estimate (medium-fast growth, trainers fully evolved at level 57, a team of six sharing evenly): Kanto's 263 ordinary trainers (643 Pokémon) and the eight Leaders once take a team from 63 to about 79, or from 70 to about 84. From 90 to 100 is the slow stretch: about 13 runs of the League without Mt. Silver's trainers.

**Ordinary trainers:** a rule, not 263 hand-made teams: the same Pokémon, fully evolved. All count as unbeaten again when the League opens. Gym trainers included; not the Sevii Islands, Team Rocket, the S.S. Anne or wild Pokémon.

**Johto's ordinary trainers** (the owner, 2026-12-25: "make all the NPCs in Johto available for rematches too, similar to how we did for Kanto"): all 207 count as unbeaten again too, once, Gym trainers, ELDER LI, the WISE TRIO, HANK and KIYO included. The agent's choices:

- **Levels** (the owner, the same day: a range as Kanto's, not 65 for everyone): Kanto's rule, by how strong each was when first met: the strongest at 50 on ROUTE 30 to 66 on VICTORY ROAD (`gen masters_trainers`). They stay there: they rose by 13 once Kanto's eight Leaders were beaten, 19 after GOLD and 25 after BLUE until 2026-12-28, which put Gym trainers above their Leaders (70 to 77); the owner had it taken out, since Kanto's trainers and Leaders do not rise either (`tools/tests/check_gym_levels.py`). Their VS SEEKER teams have the same levels, so that the two agree. Teammates keep their distance from the strongest. Fully evolved, as in Kanto; since the summit their VS SEEKER teams are, too. Prize money follows the level. Before the summit the VS SEEKER's teams are at 65, as they were.
- **VS SEEKER for the rest of the routes** (the owner, the same day): the 22 trainers of Routes 26, 27, 44, 45 and 46 that had no rematch, WAYNE in ILEX FOREST and NATHAN at the RUINS OF ALPH have one now, from the first VS SEEKER on, not only after the summit.
- **Not included:** the story's battles (Team Rocket, SILVER, GOLD, MAX, EUSINE), the Leaders and the League (they have rematches of their own), and ROUTE 28 and MT. SILVER, first met after the summit.
- **A save already past the summit** gets it too, the next time a map loads (`VAR_MASTERS_JOHTO`, `TryBringBackJohtoTrainers`).
- **Lines:** the first one met says that Johto has been training, too. HANK, KIYO and the WISE TRIO (in TIN TOWER once SUICUNE has been met) have new words. Nobody gives their gift twice.

Check: `tools/tests/check_johto_trainers.py`, which battles all 207.

**Strength:** IVs by Leader 17, 19, 21, 23, 25, 27, 29, then 31 from GIOVANNI on; ordinary trainers about 10. EVs 85 in every stat for Leaders and above, none for ordinary trainers. Two FULL RESTOREs each.

## The Leaders' teams

The owner's spreadsheet, in its order, the ace last. Changes agreed: CRADILY has GIGA DRAIN and RECOVER for SUNNY DAY and SOLARBEAM (they would undo TYRANITAR's sandstorm, which is why it leads); SABRINA has SLOWBRO for STARMIE; TYPHLOSION keeps THUNDERPUNCH (legal in Emerald); LUGIA keeps AEROBLAST. KOGA has no legendary.

**Brock**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Tyranitar | 72 | Hard Stone | Crunch, Earthquake, Rock Slide, Dragon Dance |
| Golem | 68 | Soft Sand | Flamethrower, Explosion, Rock Slide, Earthquake |
| Cradily | 69 | Miracle Seed | Giga Drain, Rock Slide, Earthquake, Recover |
| Aerodactyl | 70 | Hard Stone | Steel Wing, Ancientpower, Wing Attack, Earthquake |
| Omastar | 71 | Hard Stone | Ice Beam, Spikes, Surf, Ancientpower |
| Regirock | 73 | Hard Stone | Rock Slide, Curse, Earthquake, Ancientpower |

**Misty**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Gyarados | 69 | Leftovers | Surf, Hyper Beam, Dragon Dance, Earthquake |
| Poliwrath | 70 | Mystic Water | Bulk Up, Hypnosis, Brick Break, Waterfall |
| Vaporeon | 71 | Mystic Water | Surf, Ice Beam, Bite, Toxic |
| Lapras | 72 | Mystic Water | Thunderbolt, Body Slam, Ice Beam, Surf |
| Starmie | 73 | Mystic Water | Surf, Psychic, Recover, Thunderbolt |
| Kyogre | 74 | Mystic Water | Calm Mind, Ice Beam, Surf, Thunder |

**Surge**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Magneton | 70 | Magnet | Metal Sound, Tri Attack, Thunderbolt, Thunder Wave |
| Ampharos | 71 | Magnet | Thunder Wave, Strength, Thunderbolt, Iron Tail |
| Lanturn | 72 | Magnet | Thunder Wave, Ice Beam, Surf, Thunderbolt |
| Electabuzz | 73 | Magnet | Psychic, Thunderbolt, Light Screen, Brick Break |
| Jolteon | 74 | Magnet | Thunderbolt, Thunder Wave, Shock Wave, Quick Attack |
| Zapdos | 75 | Magnet | Thunder Wave, Drill Peck, Thunderbolt, Steel Wing |

**Erika**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Vileplume | 71 | Miracle Seed | Petal Dance, Mega Drain, Acid, Sleep Powder |
| Tropius | 72 | Miracle Seed | Aerial Ace, Body Slam, Sunny Day, Solar Beam |
| Breloom | 73 | Miracle Seed | Brick Break, Mega Drain, Leech Seed, Bulk Up |
| Ludicolo | 74 | Leftovers | Ice Beam, Fury Swipes, Giga Drain, Surf |
| Meganium | 75 | Miracle Seed | Body Slam, Toxic, Razor Leaf, Light Screen |
| Celebi | 76 | Twistedspoon | Psychic, Calm Mind, Baton Pass, Giga Drain |

**Koga**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Muk | 72 | Focus Band | Toxic, Explosion, Minimize, Sludge Bomb |
| Tentacruel | 73 | Mystic Water | Ice Beam, Supersonic, Surf, Sludge Bomb |
| Nidoking | 74 | Soft Sand | Earthquake, Thunderbolt, Sludge Bomb, Toxic |
| Venomoth | 75 | Twistedspoon | Toxic, Psychic, Leech Life, Supersonic |
| Gengar | 76 | Leftovers | Sludge Bomb, Confuse Ray, Shadow Ball, Curse |
| Crobat | 77 | Poison Barb | Poison Fang, Air Cutter, Confuse Ray, Bite |

**Sabrina**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Jynx | 73 | Twistedspoon | Calm Mind, Lovely Kiss, Ice Beam, Psychic |
| Slowbro | 74 | Twistedspoon | Surf, Psychic, Ice Beam, Calm Mind |
| Gardevoir | 75 | Twistedspoon | Calm Mind, Psychic, Double Team, Thunderbolt |
| Alakazam | 76 | Twistedspoon | Calm Mind, Reflect, Shadow Ball, Psychic |
| Metagross | 77 | Twistedspoon | Earthquake, Psychic, Meteor Mash, Rock Slide |
| Lugia | 78 | Sharp Beak | Calm Mind, Psychic, Recover, Aeroblast |

**Blaine**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Magmar | 74 | Charcoal | Thunderpunch, Flamethrower, Sunny Day, Psychic |
| Typhlosion | 75 | Charcoal | Thrash, Flamethrower, Thunderpunch, Crush Claw |
| Houndoom | 76 | Charcoal | Flamethrower, Faint Attack, Fire Blast, Crunch |
| Blaziken | 77 | Charcoal | Brick Break, Bulk Up, Flamethrower, Aerial Ace |
| Arcanine | 78 | Charcoal | Iron Tail, Body Slam, Flamethrower, Extremespeed |
| Moltres | 79 | Charcoal | Flamethrower, Overheat, Steel Wing, Sunny Day |

**Giovanni**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Donphan | 75 | Soft Sand | Body Slam, Earthquake, Defense Curl, Rollout |
| Nidoqueen | 76 | Soft Sand | Crunch, Ice Beam, Earthquake, Flamethrower |
| Nidoking | 77 | Soft Sand | Rock Slide, Thunderbolt, Ice Beam, Earthquake |
| Flygon | 78 | Soft Sand | Dragon Claw, Crunch, Hyper Beam, Earthquake |
| Swampert | 79 | Soft Sand | Ice Beam, Surf, Body Slam, Earthquake |
| Groudon | 80 | Soft Sand | Slash, Bulk Up, Earthquake, Fire Blast |

Each Leader gives prize money and a strong TM of their type.

## The Elite Four and BLUE

The owner's spreadsheet (2026-12-18), with the changes agreed after checking it: two moves FireRed's Pokémon cannot learn, and three Dragon Dance sets whose moves Dragon Dance did not help (in Generation 3 a move's type decides whether it is physical or special; Dragon and Dark are special). BRUNO has no legendary: Generation 3 has no Fighting one.

**Lorelei**

Walrein and Piloswine had each other's moves in the spreadsheet; swapped back, all are learnable.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Walrein | 82 | NeverMeltIce | Hail, Body Slam, Surf, Ice Beam |
| Piloswine | 82 | NeverMeltIce | AncientPower, Earthquake, Ice Beam, Hail |
| Jynx | 83 | NeverMeltIce | Calm Mind, Ice Punch, Lovely Kiss, Psychic |
| Lapras | 84 | NeverMeltIce | Ice Beam, Body Slam, Surf, Thunderbolt |
| Regice | 85 | NeverMeltIce | Ice Beam, Thunder Wave, Thunderbolt, Explosion |
| Articuno | 86 | NeverMeltIce | Aerial Ace, Steel Wing, Ice Beam, Reflect |

**Bruno**

Medicham: Shadow Ball for Calm Mind. It is physical here, so its doubled Attack powers it, and it is the team's only move against Ghost types.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Steelix | 83 | Soft Sand | Iron Tail, Earthquake, Crunch, Rock Slide |
| Poliwrath | 84 | Black Belt | Ice Beam, Brick Break, Surf, Bulk Up |
| Medicham | 84 | TwistedSpoon | Brick Break, Shadow Ball, Psychic, Bulk Up |
| Heracross | 86 | Black Belt | Bulk Up, Brick Break, Rock Slide, Megahorn |
| Hitmonlee | 86 | Black Belt | Rock Slide, Bulk Up, Hi Jump Kick, Brick Break |
| Machamp | 88 | Black Belt | Rock Slide, Cross Chop, Bulk Up, Brick Break |

**Agatha**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Dusclops | 85 | Leftovers | Confuse Ray, Shadow Punch, Curse, Double Team |
| Banette | 86 | Spell Tag | Shock Wave, Will-o-Wisp, Curse, Shadow Ball |
| Crobat | 87 | Poison Barb | Confuse Ray, Aerial Ace, Steel Wing, Sludge Bomb |
| Arbok | 88 | Poison Barb | Glare, Rock Slide, Sludge Bomb, Earthquake |
| Gengar | 89 | Spell Tag | Shadow Ball, Psychic, Thunderbolt, Explosion |
| Mewtwo | 90 | TwistedSpoon | Psychic, Shadow Ball, Brick Break, Calm Mind |

**Lance**

Kingdra: Rain Dance for Dragon Dance (Swift Swim doubles its Speed in rain, which also powers Surf). Salamence: Earthquake for Flamethrower. Rayquaza: ExtremeSpeed and Earthquake for Fly and Crunch. On 2026-12-27 the project owner, having beaten LANCE, had Rayquaza's Dragon Dance changed to Flamethrower: three of LANCE's POKéMON often opened by raising their stats, which gave Ice types a free turn.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Flygon | 88 | Soft Sand | Rock Slide, Crunch, Earthquake, Dragon Claw |
| Kingdra | 88 | Mystic Water | Surf, Ice Beam, Rain Dance, Hyper Beam |
| Dragonite | 89 | Dragon Fang | Thunderbolt, Wing Attack, Hyper Beam, Dragon Claw |
| Salamence | 89 | Dragon Fang | Earthquake, Aerial Ace, Dragon Dance, Dragon Claw |
| Latios | 90 | TwistedSpoon | Dragon Claw, Calm Mind, Recover, Psychic |
| Rayquaza (shiny) | 92 | Dragon Fang | Flamethrower, ExtremeSpeed, Earthquake, Dragon Claw |

**Blue**

Three of his Pokémon follow the starter the player chose in their first journey (VAR_STARTER_MON). His own starter is the one strong against theirs, with a legendary beast and an Eevee evolution of the same three types. The sets for those seven Pokémon, other than the owner's BLASTOISE, ENTEI and JOLTEON, are the agent's.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Jirachi | 92 | TwistedSpoon | Doom Desire, Psychic, Calm Mind, Shock Wave |
| *Eevee evolution* | 94 | | |
| Tyranitar | 96 | Hard Stone | Crunch, Rock Slide, Earthquake, Dragon Dance |
| *Legendary beast* | 96 | | |
| Latias | 98 | Dragon Fang | Dragon Claw, Psychic, Aerial Ace, Calm Mind |
| *Starter* | 100 | | |

| Player started with | Eevee evolution (94) | Legendary beast (96) | Starter (100) |
|---|---|---|---|
| CHARMANDER | Jolteon | Entei | Blastoise |
| SQUIRTLE | Flareon | Suicune | Venusaur |
| BULBASAUR | Vaporeon | Raikou | Charizard |

| Pokémon | Item | Moves |
|---|---|---|
| Jolteon | Magnet | Thunderbolt, Thunder Wave, Agility, Baton Pass |
| Flareon | Charcoal | Flamethrower, Shadow Ball, Iron Tail, Baton Pass |
| Vaporeon | Mystic Water | Surf, Ice Beam, Acid Armor, Baton Pass |
| Entei | Charcoal | Flamethrower, Calm Mind, Body Slam, Fire Blast |
| Suicune | Mystic Water | Surf, Calm Mind, Ice Beam, Mirror Coat |
| Raikou | Magnet | Thunderbolt, Calm Mind, Crunch, Reflect |
| Blastoise | Mystic Water | Earthquake, Ice Beam, Surf, Rain Dance |
| Venusaur | Miracle Seed | Giga Drain, Sludge Bomb, Sleep Powder, Earthquake |
| Charizard | Charcoal | Flamethrower, Dragon Claw, Earthquake, Aerial Ace |

Entei: Fire Blast for Swagger, which raised the target's Attack (it cannot learn Extrasensory).

## BRENDAN, MAY and GOLD

The owner chose the Pokémon (2026-12-18); levels, items and moves are the agent's. Each battles once in KANTO (GOLD as the second Leader falls, BRENDAN in CELADON GYM, MAY outside SAFFRON GYM) and once more later: BRENDAN and MAY on MT. SILVER, GOLD as Champion. Same team both times, except GOLD and BRENDAN, ace last, each Pokémon a level below the next. IV 31, EV 85 in every stat, two FULL RESTOREs.

The Hoenn starter follows the KANTO starter the player chose, as BLUE's team does (VAR_STARTER_MON; the owner's choice, 2026-12-18):

| Player started with | BRENDAN (same type) | MAY (the type it beats) |
|---|---|---|
| CHARMANDER | Blaziken | Sceptile |
| SQUIRTLE | Swampert | Blaziken |
| BULBASAUR | Sceptile | Swampert |

**Brendan**

In KANTO he has SLAKING at level 77 (Silk Scarf: Body Slam, Earthquake, Shadow Ball, Hyper Beam) in DEOXYS's place, the agent's pick of the owner's two, SHEDINJA being the other: HYPER BEAM's lost turn falls on the turn TRUANT costs it anyway. DEOXYS is for MT. SILVER, and nobody mentions it before. He walks in behind the player, who has taken two steps into CELADON GYM; he has beaten three GYMs and never had the chance to see what the player is all about (the owner, 2026-12-19). He comes every time until he is beaten, then heals the player's team (the agent's).

| Pokémon | Kanto | Mt. Silver | Item | Moves |
|---|---|---|---|---|
| Manectric | 72 | 86 | Magnet | Thunderbolt, Iron Tail, Crunch, Thunder Wave |
| Absol | 73 | 87 | Scope Lens | Swords Dance, Slash, Shadow Ball, Iron Tail |
| Gardevoir | 74 | 88 | TwistedSpoon | Psychic, Calm Mind, Thunderbolt, Hypnosis |
| Crobat | 75 | 89 | Sharp Beak | Aerial Ace, Sludge Bomb, Shadow Ball, Confuse Ray |
| Hoenn starter | 76 | 90 | see below | see below |
| Deoxys (Slaking in Kanto) | 77 | 91 | TwistedSpoon | Psycho Boost, Superpower, Shadow Ball, Recover |

**May**

The owner gave her Pokémon in no order; the agent made METAGROSS her ace.

| Pokémon | Kanto | Mt. Silver | Item | Moves |
|---|---|---|---|---|
| Breloom | 74 | 87 | Black Belt | Spore, Sky Uppercut, Leech Seed, Mach Punch |
| Magneton | 75 | 88 | Magnet | Thunderbolt, Thunder Wave, Tri Attack, Reflect |
| Milotic | 76 | 89 | Leftovers | Surf, Ice Beam, Recover, Toxic |
| Salamence | 77 | 90 | Dragon Fang | Dragon Claw, Flamethrower, Earthquake, Aerial Ace |
| Hoenn starter | 78 | 91 | see below | see below |
| Metagross | 79 | 92 | Metal Coat | Meteor Mash, Earthquake, Psychic, Agility |

**Gold**

In KANTO he has the team of his VICTORY ROAD battle, with the same items and moves, at level 70 to 75: UMBREON 70, PIDGEOT 71, SUDOWOODO 72, HERACROSS 73, POLITOED 74, his JOHTO starter 75 (the one he had there). The team below is for his second battle, as Champion, and must be a surprise: nothing he or anyone says before it may mention HO-OH (the owner, 2026-12-18). GIOVANNI, beaten the first time, hints that somebody is ahead without naming him: "You are the second to get this far. The first was in a hurry." (the owner, 2026-12-26).

| Pokémon | Champion | Item | Moves |
|---|---|---|---|
| Umbreon | 89 | Leftovers | Moonlight, Toxic, Confuse Ray, Faint Attack |
| Meganium | 90 | Miracle Seed | Giga Drain, Earthquake, Leech Seed, Light Screen |
| Feraligatr | 91 | Mystic Water | Surf, Ice Beam, Earthquake, Crunch |
| Typhlosion | 92 | Charcoal | Flamethrower, Overheat, Earthquake, Brick Break |
| Snorlax | 93 | Leftovers | Body Slam, Curse, Earthquake, Rest |
| Ho-Oh | 94 | Charcoal | Sacred Fire, Calm Mind, Recover, Thunderbolt |

**Hoenn starters** (the same set for BRENDAN and MAY)

| Pokémon | Item | Moves |
|---|---|---|
| Blaziken | Charcoal | Blaze Kick, Sky Uppercut, Bulk Up, Rock Slide |
| Swampert | Mystic Water | Earthquake, Surf, Ice Beam, Rock Slide |
| Sceptile | Miracle Seed | Leaf Blade, Dragon Claw, Earthquake, Leech Seed |

Notes: GOLD's TYPHLOSION gets EARTHQUAKE and BRICK BREAK rather than THUNDERPUNCH, which FireRed cannot teach it. DEOXYS is FireRed's normal form. BRENDAN's DEOXYS and GOLD's HO-OH are the same Pokémon the player can catch (DEOXYS as the last prize); kept: in this story a legendary is extremely rare, not one of a kind (the owner, 2026-12-18). GOLD's HO-OH has THUNDERBOLT in EARTHQUAKE's place since 2026-12-27 (the owner): CALM MIND raises it, SACRED FIRE has only 5 PP, and TYPHLOSION already has EARTHQUAKE.

SILVER keeps the Pokémon, moves and items of his Johto League rematch, raised to 88 to 93 on Mt. Silver only. Legendaries nobody uses yet: MEW, REGISTEEL.

BRENDAN and MAY use the Ruby and Sapphire art already in FireRed.

## LEAF

The project owner's character (2026-12-22), in place of Crystal's rival battle in MT. MOON (SILVER is JOHTO's Champion here and fights on MT. SILVER). She took the seat of KANTO's Champion while the player was away in JOHTO. Her manner is Green's from the POKéMON ADVENTURES comics: a cunning, street-smart trickster who grows into a clever, protective heroine. The team is the owner's (DRAGONITE's AERIAL ACE in WING ATTACK's place, the owner, 2026-12-22); levels, places, gifts and lines are the agent's.

- **The summit:** LANCE names her after SILVER has spoken; she has kept the player's seat warm and spent a little of the prize money. After his rules: the seat belongs to nobody now, so finders keepers. She stands beside SILVER and leaves with everyone else when the screen fades.
- **MT. MOON, 1F, beside the northwest ladder** (7,5), the one that leads on through the cave (the owner moved her there from the ROUTE 4 mouth, 2026-12-24; the tile is the agent's), from the summit on: she is picking up MOON STONES to sell. She asks; NO costs nothing and she stays. Beaten, she hands over a MOON STONE she "found" and leaves for VICTORY ROAD.
- **VICTORY ROAD, 2F, by the way out to the INDIGO PLATEAU** (46,9), once she is beaten in MT. MOON: she has trained instead of collecting, no tricks. Beaten, she gives the NUGGET she came for, wants to earn the next seat, and stands up for the player. She stays, and battles again as often as asked with the same team (the owner, 2026-12-27); the NUGGET comes once. (The owner moved her here from the DARK CAVE, 2026-12-24; the spot is the agent's.)
- Both battles are optional, the first fought once; a loss is a normal whiteout and she waits. Nothing depends on them.
- IV 31, EV 85 in every stat, two FULL RESTOREs, as the other rivals. Each Pokémon a level below the next, in the spreadsheet's order.

| Pokémon | MT. MOON | VICTORY ROAD | Item | Moves |
|---|---|---|---|---|
| Machamp | 73 | 80 | Black Belt | Rock Slide, Bulk Up, Cross Chop, Brick Break |
| Dragonite | 74 | 81 | Leftovers | Thunderbolt, Aerial Ace, Flamethrower, Dragon Claw |
| Metagross | 75 | 82 | Metal Coat | Psychic, Meteor Mash, Shadow Ball, Earthquake |
| Lapras | 76 | 83 | NeverMeltIce | Body Slam, Thunderbolt, Ice Beam, Surf |
| Gengar | 77 | 84 | Leftovers | Confuse Ray, Sludge Bomb, Shadow Ball, Psychic |
| Tyranitar | 78 | 85 | BlackGlasses | Crunch, Rock Slide, Earthquake, Aerial Ace |

Levels: 78 sits among the three rivals met in KANTO (75, 77, 79); 85 is among LORELEI's (82 to 86), so the VICTORY ROAD battle is a rehearsal for the League. Three levels up with the Leaders (the owner, 2026-12-26; 75 and 82 before).

Open: a girl player looks like LEAF (FireRed's girl is LEAF). Not checked in play: her battles won without the one-hit cheat.

Checks: `tools/tests/check_leaf.py` (18), `tools/scenarios/leaf-summit.txt`, `leaf-mt-moon.txt`.

## ASH

ASH KETCHUM is in MT. SILVER's side room, up the second WATERFALL of Room 2 (the owner's idea, 2026-12-27; the place is the agent's). He stands at the far end of the room, past the FULL RESTORE, and speaks only when spoken to.

- **Optional**: nothing depends on him. He asks; NO costs nothing. He can be met before BLUE or after, and battles again as often as asked, always with the same team.
- **His team** is the one he had at the end of the HOENN LEAGUE (the owner's choice over RED's of Crystal, 2026-12-27; items, moves and levels are the agent's, 90 to 100 with PIKACHU leading at 100, as the owner asked).
- IV 31, EV 85 in every stat, two FULL RESTOREs, as BLUE. FireRed's Champion music. He battles as a PKMN TRAINER.
- His portrait and sprite are StreakOfSprites' (`tools/gen/ash.py`; the credits are there and in the release notes).

**Ash**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Pikachu | 100 | Light Ball | Volt Tackle, Thunderbolt, Iron Tail, Quick Attack |
| Swellow | 92 | Sharp Beak | Aerial Ace, Double-Edge, Steel Wing, Quick Attack |
| Glalie | 92 | NeverMeltIce | Ice Beam, Crunch, Earthquake, Explosion |
| Heracross | 94 | SilverPowder | Megahorn, Brick Break, Earthquake, Rock Slide |
| Snorlax | 96 | Leftovers | Body Slam, Shadow Ball, Earthquake, Rest |
| Charizard | 98 | White Herb | Overheat, Aerial Ace, Dragon Claw, Earthquake |

Checks: `tools/tests/check_mt_silver.py`; `tools/scenarios/mt-silver-ash.txt`.

## Hoenn's Leaders in Kanto's gyms

The HOENN LEAGUE, which sent BRENDAN and MAY, also lends its Leaders to the Kanto gyms of their own type (the owner's idea, 2026-12-18). They are there only after the summit. Each takes the place of the trainer standing nearest the Leader; BROCK's gym has only one trainer, so ROXANNE stands as a second one. They must be beaten before the Leader, can be fought again without limit, and have the IVs of their Kanto Leader, no EVs and two FULL RESTOREs. Their strongest Pokémon is two levels below the Kanto Leader's weakest. Teams: their last rematch team in Emerald, grown to these levels (drafted by the agent when built, for the owner's review).

| Gym | Hoenn Leader | Type | Strongest |
|---|---|---|---|
| BROCK, PEWTER | ROXANNE | Rock | 66 |
| MISTY, CERULEAN | WALLACE (the Leader of Ruby and Sapphire) | Water | 67 |
| LT. SURGE, VERMILION | WATTSON | Electric | 68 |
| SABRINA, SAFFRON | TATE & LIZA, a double battle | Psychic | 71 |
| BLAINE, CINNABAR | FLANNERY | Fire | 72 |

ERIKA, KOGA and GIOVANNI have none: Hoenn has no Grass, Poison or Ground gym. Hoenn's Elite Four have places of their own (below).

Art: the battle pictures are already in FireRed. The walking sprites come from pokeemerald, each recoloured to the nearest of FireRed's four shared palettes (ROXANNE white, WATTSON blue, the others pink), so they never need a palette of their own; in `graphics/object_events/pics/people/`. Emerald's Leaders stand and turn but never walk (three frames, WALLACE apart); they get walking frames from `tools/gen/walk_frames.py`, since trainers walk up to the player.

ROXANNE is built (2026-12-18). Her team, the agent's draft: her last Emerald rematch team with RELICANTH, RHYDON and ARMALDO for the AERODACTYL, GOLEM and OMASTAR that BROCK has, and AGGRON for STEELIX (the owner's, after playing it).

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Relicanth | 61 | Hard Stone | AncientPower, Surf, Earthquake, Yawn |
| Rhydon | 62 | Soft Sand | Rock Slide, Earthquake, Megahorn, Protect |
| Armaldo | 63 | Hard Stone | Rock Blast, Slash, Earthquake, Protect |
| Kabutops | 64 | Sitrus Berry | Swords Dance, Ice Beam, Surf, Rock Slide |
| Aggron | 65 | Metal Coat | Iron Tail, Earthquake, Rock Slide, Dragon Claw |
| Nosepass | 66 | Sitrus Berry | Double Team, Explosion, Protect, Rock Slide |

WALLACE and WATTSON are built (2026-12-18). The teams are the agent's drafts, for the owner's review.

**Wallace**: his Emerald team, with JUAN's KINGDRA for the GYARADOS that MISTY has.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Whiscash | 62 | Soft Sand | Earthquake, Surf, Amnesia, Hyper Beam |
| Tentacruel | 63 | Poison Barb | Toxic, Hydro Pump, Sludge Bomb, Ice Beam |
| Ludicolo | 64 | Miracle Seed | Giga Drain, Surf, Leech Seed, Double Team |
| Kingdra | 65 | Dragon Fang | Rain Dance, Surf, Ice Beam, Dragonbreath |
| Wailord | 66 | Mystic Water | Rain Dance, Water Spout, Double Edge, Blizzard |
| Milotic | 67 | Sitrus Berry | Recover, Surf, Ice Beam, Toxic |

**Wattson**: his last Emerald rematch team, with PLUSLE and MINUN for the ELECTABUZZ and AMPHAROS that LT. SURGE has.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Plusle | 63 | Magnet | Thunderbolt, Thunder Wave, Iron Tail, Agility |
| Minun | 64 | Magnet | Thunderbolt, Light Screen, Charm, Quick Attack |
| Electrode | 65 | Magnet | Rain Dance, Thunder, Swift, Explosion |
| Magneton | 66 | Metal Coat | Rain Dance, Thunder, Tri Attack, Supersonic |
| Raichu | 67 | Magnet | Rain Dance, Thunder, Brick Break, Slam |
| Manectric | 68 | Sitrus Berry | Thunder, Rain Dance, Crunch, Thunder Wave |

TATE & LIZA and FLANNERY are built (2026-12-19). The teams are the agent's drafts, for the owner's review.

**Tate and Liza**, a double battle: their last Emerald rematch team, grown to these levels.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Hypno | 66 | TwistedSpoon | Hypnosis, Dream Eater, Psychic, Protect |
| Slowking | 67 | TwistedSpoon | Yawn, Psychic, Surf, Protect |
| Xatu | 68 | Sitrus Berry | Psychic, Confuse Ray, Reflect, Drill Peck |
| Claydol | 69 | Soft Sand | Earthquake, Explosion, Psychic, Light Screen |
| Lunatone | 70 | Sitrus Berry | Ice Beam, Psychic, Calm Mind, Hypnosis |
| Solrock | 71 | Sitrus Berry | Sunny Day, Solar Beam, Psychic, Flamethrower |

**Flannery**: her last Emerald rematch team, with FLAREON and NINETALES for the ARCANINE and HOUNDOOM that BLAINE has.

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Flareon | 67 | Charcoal | Flamethrower, Shadow Ball, Quick Attack, Bite |
| Ninetales | 68 | Charcoal | Confuse Ray, Will-O-Wisp, Flamethrower, Sunny Day |
| Rapidash | 69 | Charcoal | Flamethrower, Solar Beam, Bounce, Agility |
| Magcargo | 70 | White Herb | Overheat, Rock Slide, Light Screen, Earthquake |
| Camerupt | 71 | White Herb | Overheat, Sunny Day, Earthquake, Rock Slide |
| Torkoal | 72 | White Herb | Overheat, Sunny Day, Explosion, Body Slam |

## Hoenn's Elite Four and STEVEN

The project owner's (2026-12-24): battles the player may take or leave, from the summit on. The places are the owner's; the teams, levels, items, moves, spots and words are the agent's, seen by the owner beforehand (teams and places) or listed for review (words). Emerald's teams, grown up: SHARPEDO is SIDNEY's from Ruby and Sapphire; GLACIA's two SEALEO became WALREIN and DEWGONG; DRAKE's SHELGON became a second SALAMENCE; SHEDINJA, CLOYSTER and GYARADOS are the sixth.

- **Where:** SIDNEY in the DARK CAVE's BLACKTHORN side, PHOEBE at the top of the POKéMON TOWER, GLACIA in the ICE PATH's 1F past the great sheet of ice, DRAKE on the DRAGON'S DEN's north shore, STEVEN by the fossils in MT. MOON B2F.
- **Order:** the four in any order; each, beaten, says where the next unbeaten one is. STEVEN comes once all four are beaten. ROXANNE, beaten, says where SIDNEY is; LANCE, at the Indigo Plateau, says where each of the four still to beat is (#130).
- They ask first (NO costs nothing), stay, and battle again without limit. Nothing depends on them.
- **Prizes** (the owner's choice, 2026-12-25), once each, at level 30: SIDNEY gives ABSOL, PHOEBE DUSKULL, GLACIA SPHEAL, DRAKE TRAPINCH, and STEVEN the player's choice of LILEEP or ANORITH. Nothing else in the game gives these six. The level and the words are the agent's: 30 is what the DRAGON SHRINE's DRATINI has, and below every one's evolution. They come right after the battle, or at the next talk for somebody beaten before the prizes existed. A full party sends them to a box; with the boxes full too, the prize waits.
- IV 31, EV 85 in every stat, two FULL RESTOREs. Levels 73 to 84 run from BROCK (73) to the League (LORELEI, 82 to 86).
- Walking sprites: pokeemerald's, on FireRed's shared palettes.
- Music: STEVEN has Emerald's Champion theme with its own instruments (`MUS_VS_HOENN_CHAMPION`; the owner's choice over the rival theme Emerald plays for his METEOR FALLS battle). The other four have FireRed's Gym Leader theme.
- Checks: `tools/tests/check_hoenn_guests.py`, `check_hoenn_hints.py`, `check_hoenn_prizes.py`; scenarios `hoenn-guests.txt`, `hoenn-hints.txt`, `hoenn-prizes.txt`.

**Sidney**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Mightyena | 73 | Silk Scarf | Crunch, Double-Edge, Shadow Ball, Sand-Attack |
| Shiftry | 74 | Miracle Seed | Extrasensory, Giga Drain, Shadow Ball, Double Team |
| Cacturne | 75 | Leftovers | Needle Arm, Faint Attack, Leech Seed, Spikes |
| Sharpedo | 76 | Mystic Water | Surf, Crunch, Ice Beam, Earthquake |
| Crawdaunt | 77 | Mystic Water | Surf, Swords Dance, Brick Break, Aerial Ace |
| Absol | 78 | Scope Lens | Swords Dance, Slash, Aerial Ace, Rock Slide |

**Phoebe**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Dusclops | 74 | Leftovers | Shadow Punch, Confuse Ray, Will-O-Wisp, Protect |
| Banette | 75 | Spell Tag | Shadow Ball, Grudge, Will-O-Wisp, Faint Attack |
| Shedinja | 76 | Focus Band | Shadow Ball, Confuse Ray, Dig, Aerial Ace |
| Sableye | 77 | BlackGlasses | Shadow Ball, Night Shade, Faint Attack, Double Team |
| Banette | 78 | TwistedSpoon | Shadow Ball, Psychic, Thunderbolt, Facade |
| Dusclops | 79 | Sitrus Berry | Shadow Ball, Ice Beam, Rock Slide, Earthquake |

**Glacia**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Glalie | 75 | NeverMeltIce | Light Screen, Crunch, Icy Wind, Ice Beam |
| Dewgong | 76 | Leftovers | Encore, Body Slam, Hail, Ice Beam |
| Cloyster | 77 | Mystic Water | Spikes, Surf, Ice Beam, Explosion |
| Walrein | 78 | NeverMeltIce | Blizzard, Body Slam, Hail, Earthquake |
| Glalie | 79 | NeverMeltIce | Shadow Ball, Explosion, Hail, Ice Beam |
| Walrein | 80 | Sitrus Berry | Surf, Body Slam, Ice Beam, Sheer Cold |

**Drake**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Salamence | 76 | Sharp Beak | Dragon Dance, Double-Edge, Rock Slide, Aerial Ace |
| Altaria | 77 | Leftovers | Dragon Dance, Double-Edge, Aerial Ace, Earthquake |
| Gyarados | 78 | Mystic Water | Dragon Dance, Double-Edge, Surf, Earthquake |
| Kingdra | 79 | Mystic Water | Dragon Dance, Surf, Body Slam, Ice Beam |
| Flygon | 80 | Soft Sand | Earthquake, Flamethrower, Crunch, Dragon Claw |
| Salamence | 81 | Sitrus Berry | Flamethrower, Dragon Claw, Rock Slide, Crunch |

**Steven**

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Skarmory | 79 | Leftovers | Toxic, Spikes, Aerial Ace, Steel Wing |
| Claydol | 80 | Soft Sand | Reflect, Light Screen, Psychic, Earthquake |
| Aggron | 81 | Metal Coat | Iron Tail, Earthquake, Thunderbolt, Dragon Claw |
| Cradily | 82 | Miracle Seed | Giga Drain, AncientPower, Ingrain, Confuse Ray |
| Armaldo | 83 | Hard Stone | Water Pulse, AncientPower, Aerial Ace, Slash |
| Metagross | 84 | Sitrus Berry | Meteor Mash, Earthquake, Psychic, Shadow Ball |

## Johto's Leaders

From the summit on, each of Johto's eight Leaders offers a battle in their own GYM, for whoever wants it: nothing depends on them, they give no gift, and they battle as often as the player asks. The Pokémon are the owner's (2026-12-24), kept as given after the agent suggested seven changes; the levels, items, moves and words are the agent's. Levels and IVs follow Kanto's eight Leaders in BADGE order (strongest 70 to 77, IVs 17 to 31), EVs 85 in every stat, two FULL RESTOREs. **Built 2026-12-24.** Check: `tools/tests/check_johto_leaders.py`; clip: `tools/scenarios/johto-leaders.txt`.

**Falkner**, VIOLET CITY (IV 17)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Murkrow | 65 | Sharp Beak | Drill Peck, Shadow Ball, Faint Attack, Confuse Ray |
| Dodrio | 66 | Silk Scarf | Drill Peck, Body Slam, Steel Wing, Quick Attack |
| Pidgeot | 67 | Sharp Beak | Aerial Ace, Double-Edge, Steel Wing, Quick Attack |
| Skarmory | 68 | Metal Coat | Drill Peck, Steel Wing, Rock Slide, Sand-Attack |
| Xatu | 69 | TwistedSpoon | Psychic, Calm Mind, Giga Drain, Confuse Ray |
| Pelipper | 70 | Mystic Water | Surf, Ice Beam, Shock Wave, Aerial Ace |

**Bugsy**, AZALEA TOWN (IV 19)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Butterfree | 66 | TwistedSpoon | Sleep Powder, Psychic, Giga Drain, Silver Wind |
| Forretress | 67 | Leftovers | Spikes, Earthquake, Rock Slide, Explosion |
| Masquerain | 68 | NeverMeltIce | Ice Beam, Giga Drain, Hydro Pump, Stun Spore |
| Venomoth | 69 | Poison Barb | Sludge Bomb, Psychic, Giga Drain, Supersonic |
| Parasect | 70 | Miracle Seed | Spore, Giga Drain, Sludge Bomb, Body Slam |
| Scyther | 71 | Sharp Beak | Swords Dance, Aerial Ace, Silver Wind, Steel Wing |

**Whitney**, GOLDENROD CITY (IV 21)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Clefable | 67 | Leftovers | Calm Mind, Ice Beam, Thunderbolt, Moonlight |
| Porygon2 | 68 | Silk Scarf | Tri Attack, Thunderbolt, Ice Beam, Recover |
| Snorlax | 69 | Chesto Berry | Body Slam, Earthquake, Shadow Ball, Rest |
| Ursaring | 70 | Scope Lens | Swords Dance, Slash, Earthquake, Rock Slide |
| Blissey | 71 | Leftovers | Softboiled, Ice Beam, Thunderbolt, Toxic |
| Miltank | 72 | Sitrus Berry | Body Slam, Earthquake, Rollout, Milk Drink |

**Morty**, ECRUTEAK CITY (IV 23)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Gengar | 68 | Poison Barb | Sludge Bomb, Psychic, Confuse Ray, Destiny Bond |
| Banette | 69 | Spell Tag | Shadow Ball, Will-O-Wisp, Curse, Destiny Bond |
| Shedinja | 70 | Lum Berry | Shadow Ball, Silver Wind, Toxic, Protect |
| Misdreavus | 71 | Leftovers | Calm Mind, Psychic, Thunderbolt, Confuse Ray |
| Stantler | 72 | Silk Scarf | Hypnosis, Body Slam, Earthquake, Shadow Ball |
| Gengar | 73 | Spell Tag | Hypnosis, Dream Eater, Shadow Ball, Thunderbolt |

**Chuck**, CIANWOOD CITY (IV 25)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Hitmonlee | 69 | Black Belt | Hi Jump Kick, Rock Slide, Earthquake, Body Slam |
| Hitmonchan | 70 | Black Belt | Sky Uppercut, Rock Slide, Earthquake, Mach Punch |
| Hariyama | 71 | Leftovers | Cross Chop, Earthquake, Rock Slide, Fake Out |
| Hitmontop | 72 | Soft Sand | Bulk Up, Brick Break, Earthquake, Rock Slide |
| Breloom | 73 | Black Belt | Spore, Focus Punch, Sky Uppercut, Sludge Bomb |
| Poliwrath | 74 | Mystic Water | Hypnosis, Brick Break, Surf, Earthquake |

**Jasmine**, OLIVINE CITY (IV 27)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Magneton | 70 | Magnet | Thunderbolt, Thunder Wave, Tri Attack, Reflect |
| Scizor | 71 | Metal Coat | Swords Dance, Steel Wing, Silver Wind, Aerial Ace |
| Skarmory | 72 | Leftovers | Spikes, Toxic, Drill Peck, Steel Wing |
| Mawile | 73 | Black Belt | Swords Dance, Brick Break, Body Slam, Rock Slide |
| Steelix | 74 | Soft Sand | Iron Tail, Earthquake, Rock Slide, Explosion |
| Registeel | 75 | Leftovers | Metal Claw, Earthquake, Thunderbolt, Toxic |

**Pryce**, MAHOGANY TOWN (IV 29)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Dewgong | 71 | Chesto Berry | Ice Beam, Surf, Signal Beam, Rest |
| Glalie | 72 | NeverMeltIce | Ice Beam, Crunch, Earthquake, Explosion |
| Delibird | 73 | Focus Band | Ice Beam, Aerial Ace, Body Slam, Quick Attack |
| Cloyster | 74 | Mystic Water | Spikes, Surf, Ice Beam, Explosion |
| Sneasel | 75 | Scope Lens | Swords Dance, Shadow Ball, Brick Break, Aerial Ace |
| Piloswine | 76 | Soft Sand | Earthquake, Ice Beam, Rock Slide, Body Slam |

**Clair**, BLACKTHORN CITY (IV 31)

| Pokémon | Level | Item | Moves |
|---|---|---|---|
| Gyarados | 72 | Leftovers | Dragon Dance, Earthquake, Double-Edge, Hydro Pump |
| Altaria | 73 | Dragon Fang | Dragon Claw, Ice Beam, Flamethrower, Sing |
| Dragonite | 74 | Lum Berry | Thunder Wave, Dragon Claw, Ice Beam, Earthquake |
| Milotic | 75 | Leftovers | Surf, Ice Beam, Recover, Toxic |
| Kingdra | 76 | Mystic Water | Dragon Dance, Body Slam, Surf, Ice Beam |
| Kingdra | 77 | Dragon Fang | Surf, DragonBreath, Ice Beam, SmokeScreen |

## Scenes along the way

Between the summit and their battles, some of the Masters League's trainers can be met where their new ace lives, looking for it or training. Each stands there with a few words until the player has beaten them. Built with the Leader or Elite Four member's own part.

| Who | Where | Ace | Status |
|---|---|---|---|
| LT. SURGE | the POWER PLANT, training | ZAPDOS | the owner's, built |
| AGATHA | CERULEAN CITY, at the mouth of CERULEAN CAVE (the agent's pick of the owner's two; CINNABAR's mansion is the other) | MEWTWO | the owner's, built |
| SABRINA, ERIKA | the WHIRL ISLANDS and ILEX FOREST, in the Johto campaign | LUGIA, CELEBI | built |
| LORELEI | the SEAFOAM ISLANDS, ARTICUNO's cave | ARTICUNO | the agent's, agreed, built |
| BLAINE | the top of MT. EMBER on ONE ISLAND, MOLTRES's home | MOLTRES | the agent's, agreed, built |
| LANCE | the DRAGON'S DEN in BLACKTHORN, at the shrine | RAYQUAZA | the agent's, agreed, built |
| MISTY | the open sea of ROUTE 20, near the SEAFOAM ISLANDS | KYOGRE | the agent's, agreed, built (the sand islet west of the SEAFOAM ISLANDS) |

Not shown: GIOVANNI (his arrival at the summit is the surprise), and KOGA and BRUNO (no legendary).

## Build order, each part play-tested

1. GOLD's visit, the summit, Kanto's trainers, BROCK. **Built 2026-12-17** (docs/johto-status.md).
2. The other seven Leaders and the three rival battles, a few GYMs at a time.
   - MISTY, LT. SURGE, WALLACE, WATTSON, GOLD's battle, LANCE's list. **Built 2026-12-18.** GOLD waits at the door of the GYM where the second Leader falls, whichever it is, and heals the player's team first (the agent's). MISTY gives TM13 ICE BEAM, LT. SURGE TM24 THUNDERBOLT (the agent's).
   - ERIKA, KOGA, BRENDAN's battle. **Built 2026-12-19.** ERIKA gives a second TM19 GIGA DRAIN, KOGA TM36 SLUDGE BOMB (the agent's).
   - SABRINA, BLAINE and GIOVANNI, TATE & LIZA, FLANNERY, MAY, BLAINE's scene. **Built 2026-12-19.** SABRINA gives TM29 PSYCHIC, BLAINE TM35 FLAMETHROWER, GIOVANNI a second TM26 EARTHQUAKE (the agent's). MAY heals the player's team after her battle (the agent's).
3. The Elite Four and GOLD. **Built 2026-12-19**, with the scenes of LORELEI, AGATHA and LANCE. The agent's choices: LANCE goes to the DRAGON'S DEN once all eight Leaders are beaten; he, not OAK, leads the player from GOLD to the Hall of Fame; no credits there (they are kept for BLUE); LANCE says that BLUE has not been seen since the summit.
4. MT. SILVER, BLUE and the ending. **Built 2026-12-20.** The agent's choices:
   - The way there: LANCE is in the Plateau's lobby after the win over GOLD and says that BLUE was seen climbing MT. SILVER; the gate below JOHTO's VICTORY ROAD then opens its west door. The POKéMON CENTER at the mountain's foot is a FLY point on JOHTO's map.
   - The nine trainers (IV 24, no EVs, VS SEEKER rematches two levels higher): CORWIN and SABINE (85) on ROUTE 28, TORIN (86) outside, BRAM (86), KAZ (87) and GIDEON (87) in Room 1, GARY (88), YSOLDE (88) and TORU (90) in Room 2. KAZ, GARY and TORU (a rival who has one of these names shares it with the trainer: fine by the project owner, 2026-12-22) (three of the names FireRed offers for the rival; the owner, 2026-12-21; they were ANSEL, ODETTE and DORIAN, and GARY became a man) carry BLUE's teams of FireRed's first Champion battle, Yellow and the FireRed rematch, and say so. KAZ's and TORU's are the versions BLUE had against the player's own starter (the owner's, 2026-12-20).
   - BRENDAN, MAY and SILVER each guard the way up (Rooms 1, 2 and 3), lost to BLUE before the player came, heal the player's team when beaten, and stay. **They battle again** as often as asked, as soon as they are beaten once; when BLUE is beaten their teams are five levels higher (the owner, 2026-12-26; the five levels and the words are the agent's), just under BLUE's 100.
   - **The Johto League has no Champion once MT. SILVER is open** (the owner, 2026-12-26): SILVER cannot be in both places with two teams. KAREN is the last battle, SILVER's room is empty, and OAK walks in, says why and leads the player to the Hall of Fame. Until GOLD is beaten SILVER is still Champion there.
   - The last win: BLUE names the player POKéMON MASTER, LANCE does so again in the Hall of Fame, the credits roll, and CONTINUE starts in PALLET TOWN. The League's attendant uses the title from then on.
   - The LEAGUE no longer gives the AURORA TICKET at the first Hall of Fame (FireRed 1.1 does); it still gives the MYSTIC TICKET. A game that already has the ticket hears another line from BLUE.
   - The celebrity on ROUTE 28 gives TM15 HYPER BEAM, which had no place yet, for Crystal's STEEL WING, which is given elsewhere.
   - SILVER battles as a PKMN TRAINER there, with his rival theme; BLUE as CHAMPION.

## Settled for part 4

- DEOXYS is level 70 on BIRTH ISLAND, as HO-OH and CELEBI (30 in FireRed).
- BLUE himself hands over the AURORA TICKET.
