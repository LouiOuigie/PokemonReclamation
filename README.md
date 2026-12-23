# Pokémon Reclamation

**Your FireRed adventure ends where this one begins.**

Pokémon Reclamation is a hack of Pokémon FireRed that picks up where the original stops. Become Kanto's Champion, finish the Sevii Islands, win the Elite Four rematch and fill 80 Pokédex entries, and Professor Oak will have somewhere new to send you. A full Johto adventure follows: eight Gyms, a new League and a story about what you'd do to get your team back.

It is made for players who have already beaten FireRed. There are no tutorials in Johto, and its Gym Leaders are meant to be real walls.

## Play

The first public release is planned for **December 29, 2026**.

- **[Numbered releases](../../releases)** · [Rolling playtest](../../releases/tag/playtest) for testers
- **[Getting started](docs/player/getting-started.md)**: from your own copy of FireRed to the title screen, step by step
- **[FAQ](docs/player/faq.md)**: hints first, spoilers only if you ask
- **[Release notes](docs/player/release-notes-v1.0.0.md)** (draft)
- **[Report a bug](../../issues/new/choose)**

You need your own copy of Pokémon FireRed (USA) 1.0. We only share the patch, never the game. You can [bring your FireRed save](docs/player/getting-started.md#can-i-use-my-old-firered-save).

## What you can play today

- **Kanto and the Sevii Islands**, as in FireRed, with trade evolutions that don't need a trade.
- **The whole Johto story**, from your arrival to its ending.
- **A post-game** beyond that ending. It is playable, but less tested and still being polished.

## What isn't finished

- **Day and night:** the game has a clock, evening and night colors outdoors, and Eevee becomes Espeon or Umbreon by it. The wild Pokémon are the same at every hour.
- **Pokédex:** by our count, all of the first 251 Pokémon can be obtained in one save. We haven't yet done it in one play-through.

## Why we're making it

> ⚠️ **Story spoilers.** This is the idea the whole game is built on. If you want to be surprised, play first.

<details>
<summary>Show the story and the ethos</summary>

Pokémon Reclamation is a FireRed hack in which the Kanto Champion, robbed of their team by Team Rocket, rebuilds from nothing across Crystal's Johto to defeat their own stolen champion team, then returns home to a Kanto that finally fights for real, all the way to level 100.

### Version 1: the comeback

Pokémon Reclamation is a FireRed hack in which the Kanto Champion, robbed of their team by Team Rocket, rebuilds from nothing across Crystal's Johto and proves themselves by defeating their own stolen champion team. It is made for players who have already beaten FireRed: Johto is played under FireRed's rules and level curve, without tutorials, and its leaders are meant to be real walls. Crystal's towns, rivals and story are the stage, and they bend to serve the comeback. Getting the old team back is a reward, not the point. The point is that the new team, built by hand from a single Johto starter, turns out to be every bit as strong.

### Version 2: the challenge that never runs out

In FireRed the hardest opponents stop in the seventies, so a well-raised team runs out of reasons to grow long before level 100, and the game goes quiet just when the player is strongest. Version 2 exists so that never happens. Once the old team is back, Kanto's Gym Leaders, the Elite Four and the Champion reveal that the battles that won the player their badges were held back, and they ask for rematches with the teams they really fight with. Each step of that climb is stronger than the last, until the final opponents stand at the very top of the level range. The ethos is simple: every level a player earns should matter, there should always be someone worth beating, and raising a team to 100 should be the way to win, not a pastime after the game is over.

</details>

## Development

The game, generators and tests share one history from [the merge](docs/adr/0012-one-repository.md) onward. Change them together in one pull request. Only the Crystal and Gold reference sources are submodules.

Clone with full history so map lint can compare against the original FireRed revision. Install [uv](https://docs.astral.sh/uv/) and the platform dependencies in [game/INSTALL.md](game/INSTALL.md).

The project tool uses Python 3.15 or newer. With a current version of uv, run `uv python install --upgrade 3.15` to get the latest 3.15 patch release. The script installs its own Python dependencies.

On Debian or Ubuntu, this installs everything besides uv for both the game and headless playtesting.

```sh
sudo apt install build-essential git binutils-arm-none-eabi pkg-config cmake libpng-dev zlib1g-dev
```

Use the commands below in place of the upstream checkout and build steps.

```sh
git clone --recurse-submodules https://github.com/LouiOuigie/PokemonTBD.git PokemonReclamation
cd PokemonReclamation
git clone https://github.com/pret/agbcc
(cd agbcc && ./build.sh && ./install.sh ../game)
tools/reclamation.py build
tools/reclamation.py lint
```

The release build is `game/pokefirered.gba`. For a playtest from Oak’s Summons, run `tools/reclamation.py build-playtest summons`. Open `roms/pokefirered-debug-playtest.gba` in your emulator.

### Headless playtesting on Linux and macOS

See [Running a playtest](docs/playtesting/README.md) for player briefs, full Kanto and short starts, and how to hand off a save.

You can play through a scenario from the terminal without opening an emulator window. On macOS, add CMake to the game dependencies (`brew install cmake`). Run these commands from the project root. Clone mGBA only once.

```sh
git clone --depth 1 --branch 0.10.5 https://github.com/mgba-emu/mgba mgba-src
tools/reclamation.py emu build
tools/reclamation.py rebuild-all summons --no-release
tools/reclamation.py emu new demo summons --boot
tools/reclamation.py py tools/play.py demo "text 80" "walk down 2" shot
tools/reclamation.py emu state demo --flag FLAG_RECEIVED_JOHTO_SUMMONS
```

The play command finishes Oak’s dialogue, walks two tiles and prints the screenshot path. The last command resumes the saved session. Expect Oak’s lab at `(6,6)` with the Summons flag set.

To keep playing, pass more commands to `tools/reclamation.py py tools/play.py demo`. Running `emu new` with the same name replaces the session.

### Updating an existing checkout

Before pulling the merge, check both `git status` and `git -C pokeTBD status`. Preserve local commits, edits, saves and untracked files in both repositories. A fresh clone alongside the old checkout lets you keep the original build and saves intact.

To update in place after backing up, run these from a clean checkout on `main`. Deinitializing removes the old submodule working directory, including local build products.

```sh
git submodule deinit -- pokeTBD
git pull --ff-only
git submodule update --init --recursive
(cd agbcc && ./install.sh ../game)
tools/reclamation.py build
```

If you built agbcc elsewhere, run its installer from there with the absolute path to `game/`. Keep backups of cartridge saves. Emulator sessions and logs now live in `.reclamation/`.
