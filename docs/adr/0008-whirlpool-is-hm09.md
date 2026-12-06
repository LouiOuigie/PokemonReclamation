# Whirlpool is HM09, for any Water-type Pokémon

Crystal's whirlpools (Route 41, the Whirl Islands, later the Dragon's Den) are crossed with HM06 WHIRLPOOL. FireRed has eight HMs, and its HM06 is ROCK SMASH, which this project already uses. The project owner decided on 2026-12-05 that WHIRLPOOL becomes a new HM09, and that any Water-type Pokémon can learn it.

## Consequences

- HM09 is item 347 (FireRed's empty ITEM_15B); NUM_HIDDEN_MACHINES is 9, and code that assumed HM08 was the last HM now goes to HM09. Lance gives it in the Rocket Hideout, as Crystal's HM06. Its field use needs the GLACIERBADGE, everywhere (there is no Kanto ninth badge).
- Whirlpool cells are solid metatile 0x318 in the Viridian City tileset with the new behaviour MB_WHIRLPOOL (0x14, an unused gap). Facing one while surfing, A or the party menu's WHIRLPOOL turns that cell into open sea until the map reloads, as in Crystal. The Whirl Islands' caves are still shut.
- The TM case pocket has 58 slots for 59 TM and HM items; it overflows only for a player holding all 50 TMs and all 9 HMs at once, which Johto can't reach. The save layout can't grow (ADR 0003).
- Water-type compatibility is a rule, not a learnset list: every Water-type species learns it, including ones added later.
