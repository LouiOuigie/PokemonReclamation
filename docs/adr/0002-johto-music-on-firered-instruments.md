# Johto's music is Crystal's compositions on FireRed's instruments

Johto uses Crystal's soundtrack, converted from the note data in `pret/pokecrystal` and arranged with FireRed's sampled instrument sets, the same treatment FireRed gave Red and Blue's music. We prototyped New Bark Town's theme both this way and on Game Boy-style voices and compared them in-game; the FireRed-instrument version was chosen so that crossing between Kanto and Johto does not sound like switching games.

## Considered Options

- **Game Boy-style voices**: closest to Crystal and nearly automatic to produce, but clashes with Kanto's sound.
- **Reusing FireRed's tracks**: no work, but Johto would have no identity of its own.
- **HeartGold-style arrangements**: a full re-arrangement per track, and busier than FireRed's sound.

## Consequences

Each track needs its instruments chosen by hand after conversion (`tools/tbd.py music`, whose profiles are all FireRed-instrument ones; `firered` is the default). The Game Boy voice set built for the prototype (`voicegroup191`, its Crystal wave samples and the `gb` profile) was removed on 2026-12-04 because nothing used it; git history keeps it if radios or jingles ever want it.
