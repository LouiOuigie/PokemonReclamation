# Pokémon Reclamation v1.0.0

**The first public release.** December 29, 2026.

FireRed's story is over. Yours isn't. Become Kanto's Champion, finish the Sevii Islands, win the Elite Four rematch and fill 80 Pokédex entries, and Professor Oak will have somewhere new to send you. A full Johto adventure follows: eight Gyms, a new League and a story about what you'd do to get your team back.

## Download

Download **`PokemonReclamation-v1.0.0.bps`** below. It is a patch, not a game. You need your own copy of **Pokémon FireRed (USA) 1.0**.

- SHA-1 of the FireRed you need: `41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc`
- FireRed 1.1 will not work.
- SHA-1 after patching: `898ccf47819c2d0c73a5b203bf8ab4cbd9b6e5c1`

New to this? Follow the [getting started guide](https://github.com/LouiOuigie/PokemonReclamation/blob/main/docs/player/getting-started.md). For questions, see the [FAQ](https://github.com/LouiOuigie/PokemonReclamation/blob/main/docs/player/faq.md).

## What you can play

- All of FireRed's Kanto and the Sevii Islands.
- A full Johto campaign after it, with eight Gyms and a new League, complete through the story's ending.
- Trade evolutions without trading.
- Day, evening and night. A full day takes two hours of play, and TIME in the OPTION menu moves the clock.
- A post-game beyond the ending. It is included, but less tested and still being polished.

## Known limitations

- **Day and night** change the colors outdoors and whether Eevee becomes Espeon or Umbreon. Wild Pokémon and people are the same at every hour.
- **Pokédex:** by our count, all of the first 251 can be obtained in one save. We haven't yet done it in one play-through.
- **Post-game:** only one person has beaten its required battles so far, so its difficulty is less tested than the story's.
- **Portraits:** most Johto Trainers use FireRed's portraits. This is on purpose.
- **PKHeX** may call Pokémon caught in Johto illegal, because it doesn't know where they were met.

## Saves

Back up your save before you patch or update. Use the game's own SAVE, not emulator save states.

<!-- The first three rows come from tools/tests/check_release.py and check_saves.py, run on the normal game of 52a298186 in our own emulator tool. Run both again if the release build changes. -->
| Save | Result |
|---|---|
| New game in v1.0.0 | Works |
| FireRed (USA) 1.0 save, before the Elite Four rematch | Works. Choose CONTINUE. |
| FireRed (USA) 1.0 save, after the Elite Four rematch | Works, but beat the rematch once more so that Oak comes to you. |
| LeafGreen, FireRed 1.1 or another language | Not tested |

| Emulator | Result |
|---|---|
| mGBA (computer) | Works. Saving, closing and continuing work. |
| Delta (iPhone) | Works. Saving, closing and continuing work. Last tested on December 25, on a build from shortly before the release. |
| Others | Not tested |

### Updating your save

This is the first release, so there is no earlier version to update from. Saves from playtest builds are not supported.

**You can start now and keep your save.** Every v1 update will load in-game saves from earlier v1 releases without conversion. Before each update we load a save from the release before it, play on, save and continue. Its notes will list the versions we tested. If a future major version changes the save format in a way that requires conversion, we’ll include a converter with that release. Older releases will stay available.

This covers in-game saves only, not emulator save states. The guide explains [how to update](https://github.com/LouiOuigie/PokemonReclamation/blob/main/docs/player/getting-started.md#update-to-a-new-version).

## Found a bug?

[Report it here](https://github.com/LouiOuigie/PokemonReclamation/issues/new/choose). Please look through the [known bugs](https://github.com/LouiOuigie/PokemonReclamation/issues?q=is%3Aissue%20label%3Abug) first. Don't attach your ROM or your save.

## Credits

**Pokémon Reclamation** is made by [Louie](https://github.com/LouiOuigie) and [Max](https://github.com/vegerot).

We used AI tools, including Claude and Codex, to write code and documents and to make some of the art, with Louie and Max directing the work.

It is built on the work of others:

- **[pret/pokefirered](https://github.com/pret/pokefirered)** and its contributors, whose reconstruction of FireRed's source code is the base of this game.
- **[pret/pokecrystal](https://github.com/pret/pokecrystal)**, the reference for Johto's maps, story and music.
- **[pret/pokegold](https://github.com/pret/pokegold)**, a second reference for Johto.
- **[pret/pokered](https://github.com/pret/pokered)**, the source for one piece of music.
- **[pret/pokeemerald](https://github.com/pret/pokeemerald)**, the source for some character sprites and one battle theme.
- **[pret/agbcc](https://github.com/pret/agbcc)**, the compiler.
- **[Bulbagarden Archives](https://archives.bulbagarden.net/)**, where we found the HeartGold and SoulSilver portraits used for some Johto characters.
- **[StreakOfSprites' Ash Ketchum Sprite Set](https://www.deviantart.com/streakofsprites/art/Ash-Ketchum-Sprite-Set-435950341)**, Ash's battle portrait and walking sprite, with thanks to **akuma-tsubasa** (the portrait's base) and **Metapod23** (the walking sprite's base).
- **[mGBA](https://mgba.io/)**, used for testing, and **[Floating IPS](https://github.com/Sir-Walrus/Flips)**, used to make the patch.

Pokémon belongs to Nintendo, Creatures Inc. and GAME FREAK inc. This is a free fan project. It is not affiliated with or endorsed by them. Please don't sell it.
