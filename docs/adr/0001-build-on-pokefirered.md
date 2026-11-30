# Build on pret/pokefirered, not pokeemerald-expansion

The hack extends FireRed's post-game, so it is built directly on the `pret/pokefirered` decompilation: Kanto and the Sevii Islands are already there, and the Johto campaign is rebuilt inside the FireRed engine under Gen 3 rules, with `pret/pokecrystal` used only as a content reference (the GBC engine cannot be linked into a GBA game). We accept the costs of this base: no modern battle mechanics, basic trainer AI, and no clock, so day/night has to be built from scratch.

## Considered Options

- **pokeemerald-expansion**: modern battle engine, better AI, a clock already present, large community. Rejected because all of FireRed's Kanto and Sevii maps and scripts would have to be ported first, and its mechanics differ from FireRed's.
- **A community port of the expansion onto pokefirered**: has Kanto and modern mechanics, but its completeness and maintenance were not verified, and modern mechanics are not wanted.

## Consequences

Johto maps, scripts and text are in a format shared by all three bases and would survive a later switch. Engine work (the Theft, sealed PC boxes, the Reclamation battle, day/night) would not carry over cleanly.
