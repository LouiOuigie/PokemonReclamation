# Johto's music is Crystal's compositions on FireRed's instruments

Johto uses Crystal's soundtrack, converted from the note data in `pret/pokecrystal` and arranged with FireRed's sampled instrument sets, the same treatment FireRed gave Red and Blue's music. We prototyped New Bark Town's theme both this way and on Game Boy-style voices and compared them in-game; the FireRed-instrument version was chosen so that crossing between Kanto and Johto does not sound like switching games.

## Considered Options

- **Game Boy-style voices**: closest to Crystal and nearly automatic to produce, but clashes with Kanto's sound.
- **Reusing FireRed's tracks**: no work, but Johto would have no identity of its own.
- **HeartGold-style arrangements**: a full re-arrangement per track, and busier than FireRed's sound.

## Consequences

Each track needs its instruments chosen by hand after conversion (`tools/reclamation.py music`, whose profiles are all FireRed-instrument ones; `firered` is the default). The Game Boy voice set built for the prototype (`voicegroup191`, its Crystal wave samples and the `gb` profile) was removed on 2026-12-04 because nothing used it; git history keeps it if radios or jingles ever want it.

## Exception: PROF. OAK's last battle (the project owner, 2026-12-20)

It plays Red and Blue's last-battle theme with the Game Boy's own sound, as an homage to the first games (MUS_VS_OAK). Here sounding like another game is the point. The notes are `audio/music/finalbattle.asm` from `pret/pokered`, converted by `tools/reclamation.py music finalbattle.asm OUT.mid --profile gameboy-finalbattle`; `voicegroup191` came back with only the voices the song uses. The GBA still has the Game Boy's sound channels, so they play it directly. BLUE keeps FireRed's arrangement of the same theme.

**Changed 2026-12-21 (the project owner):** the exception now covers two battles. OAK's plays RED's battle theme from Crystal (the Champion theme, `pokecrystal/audio/music/championbattle.asm`, profile `gameboy-championbattle`, MUS_VS_OAK), and Red and Blue's last-battle theme above moved to BLUE's battle on MT. SILVER (MUS_VS_BLUE_LAST). Both use `voicegroup191`, which gained Crystal's wave 4. Champion SILVER keeps the same Crystal theme on FireRed's instruments (MUS_VS_JOHTO_CHAMPION).
