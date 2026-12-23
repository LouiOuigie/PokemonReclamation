# Pokémon Reclamation

A Pokémon FireRed ROM hack that extends the post-game with a second campaign in Johto, based on the content of Pokémon Crystal.

## Language

### Campaigns

**Kanto campaign**:
The original FireRed game, from Pallet Town through the Sevii Islands quest and the Elite Four rematch.
_Avoid_: Base game, vanilla game

**Johto campaign**:
The added second campaign: Crystal's main story path from New Bark Town to the Indigo Plateau, played under FireRed's rules.
_Avoid_: Post-game, Crystal part, Gen 2 part

**Gold**:
The protagonist of Pokémon Gold and Crystal, here a New Bark Town boy who receives his first Pokémon the same day as the player and becomes their friendly rival through the Johto campaign.
_Avoid_: Ethan, the Johto hero, the player (the player is the Kanto Champion)

**Silver**:
The red-haired boy who steals the last of Professor Elm's starters and battles the player repeatedly, as Crystal's rival does; hostile where Gold is friendly.
A loss to Silver or Gold whites out like any trainer battle (the project owner, 2026-12-06); only Silver's first battle in Elm's lab is a free loss.
_Avoid_: The rival (there are two; name the one meant), ???

**Johto starter**:
One of Cyndaquil, Totodile and Chikorita. The player chooses first, Gold takes the one whose type beats the player's, and Silver steals the one left.
_Avoid_: Starter (alone, when the Kanto starter could be meant)

**Summons**:
Professor Oak's invitation to travel to Johto. After the credits of the Kanto Elite Four rematch he walks up to the player outside their house and looks at the Pokédex; with 80 species owned he leads them to his lab and gives the invitation there.
_Avoid_: Trigger, unlock

**Send-off**:
The battle against Professor Oak at Vermilion harbour that the player must win before boarding the ship to Johto.
_Avoid_: Oak fight, gate battle, test

**LEAF**:
A trainer who took the seat of KANTO's Champion while the player was away in JOHTO. A trickster who grows protective. She attends the summit and offers two optional battles.

### The Rocket plot

**Theft**:
The event on the way to Johto in which Team Rocket takes the player's party, bag items (key items stay; TMs and HMs go, the project owner 2026-12-06: the Champion does not keep his HMs for now, issue #31) and most of their money, and seals the PC boxes holding their Kanto Pokémon. The PC itself stays usable for Johto Pokémon.
_Avoid_: Robbery, heist, wipe, reset

**Executive Max**:
The Team Rocket Executive, new to this hack, who leads the Theft, confronts the player during the Johto campaign, and fights the Reclamation.
_Avoid_: The Rocket boss, the villain, Sable

**Stolen Party**:
The Pokémon that were in the player's party at the moment of the Theft: the team that won the Send-off.
_Avoid_: Original team, old party, Kanto team

**Lockout**:
The period between the Theft and the Reclamation, during which nothing the player had before the Theft is available: the Stolen Party, the sealed boxes and the items taken. It is about what the player has, not where the player can go.
_Avoid_: Stranding, lock

**Johto League**:
The Elite Four and Champion at the Indigo Plateau that end the Johto campaign: Will, Dori, Andrew, Karen and Champion Silver (ADR 0009). The Reclamation follows it.
_Avoid_: Indigo League, Johto Elite Four (for the whole League)

**Pokémon Reclamation**:
The game and project name (#18, #26). The game source lives in `game/`. Run the project tools with `tools/reclamation.py`.
_Avoid_: FireRed for the name of the hack. FireRed still identifies the original game and the ROM header.

**Reclamation**:
The battle against Executive Max after the player wins the Johto League, in Giovanni's office in the Rocket hideout under Mahogany, in which Max uses the Stolen Party at its real levels. Max refuses to return it even beaten; Giovanni orders him to, and that ends the Lockout (see ADR 0006 and ADR 0009).
_Avoid_: Final Rocket battle, rematch, recovery

**Masters League**:
The challenge that opens after the Reclamation: Kanto's eight Leaders at full strength, then its Elite Four, Champion Gold and, on Mt. Silver, Blue. Whoever beats them all is the Pokémon Master.
_Avoid_: Pokémon Masters, Kanto rematch, second League

**Pokémon Master**:
The title of whoever beats Blue on Mt. Silver, the last battle of the Masters League. Lance gives it in the Hall of Fame.
_Avoid_: Champion (a League's), Masters Champion

**Summit**:
The gathering in front of the Indigo Plateau at which Lance announces the Masters League. Kanto's trainers are stronger from its end on.
_Avoid_: Announcement, meeting

**Sealed boxes**:
The PC boxes that held Pokémon at the Theft. They are hidden from the PC during the Lockout and come back at the Reclamation.
_Avoid_: Locked PC, lost boxes

### Making the game

**Debug start**:
A build of the game whose new game begins at a later story point with a prepared party, flags and position (`roms/pokefirered-debug-NAME.gba`, chosen in `include/config.h`). Used for play-testing a stretch without replaying everything before it. The `summons` debug start plays the whole journey from the Summons on. Only debug starts have the START menu's CHEATS entry (1-hit KO, no damage, max money, repel), stored in flags 0x020–0x023. In a debug start's battles, L or R at the FIGHT/BAG menu also turns 1-hit KO on or off (the help system gives up L and R there).
_Avoid_: Save file, cheat ROM

**Native version**:
The experiment that plays PokemonTBD on Gen1Recomp's FireRed runtime instead of in an emulator (branch `experiment/gen1recomp`, the native decision record (`docs/adr/native-experiment-on-gen1recomp.md`)). It follows the ROM hack and is not what ships.
_Avoid_: The port (nothing is decided), the recomp, the remake

**Driver**:
The native version's Scenario: a committed script in `native/drivers/` that plays a feature through on the native runtime and prints the facts it checked.
_Avoid_: Test, bot, macro

**Scenario**:
A committed emulator script in `tools/scenarios/` that plays one feature through from a debug start and ends with the facts to check (a flag, a position, screenshots).
_Avoid_: Test script, macro
