# Pokémon Reclamation

**Your FireRed adventure ends where this one begins.**

Pokémon Reclamation is a hack of Pokémon FireRed that picks up where the original stops. Become Kanto's Champion, finish the Sevii Islands, win the Elite Four rematch and fill 80 Pokédex entries, and Professor Oak will have somewhere new to send you. A full Johto adventure follows: eight Gyms, a new League and a story about what you'd do to get your team back.

It is made for players who have already beaten FireRed. There are no tutorials in Johto, and its Gym Leaders are meant to be real walls.

<p align="center">
  <img src="docs/images/whitney.gif" width="480" alt="Whitney's Miltank takes Quilava down to 2 HP with Stomp and finishes it with Rollout">
</p>

## Play

**[Download v1.0.0](../../releases/latest)**, the first public release (December 29, 2026).

- **[All releases](../../releases)** · [Rolling playtest](../../releases/tag/playtest) for testers
- **[Getting started](docs/player/getting-started.md)**: from your own copy of FireRed to the title screen, step by step
- **[FAQ](docs/player/faq.md)**: hints first, spoilers only if you ask
- **[Release notes](docs/player/release-notes-v1.0.0.md)**
- **[Report a bug](../../issues/new/choose)**

You need your own copy of Pokémon FireRed (USA) 1.0. We only share the patch, never the game. You can [bring your FireRed save](docs/player/getting-started.md#can-i-use-my-old-firered-save).

## What you can play today

- **Kanto and the Sevii Islands**, as in FireRed, with trade evolutions that don't need a trade.
- **The whole Johto story**, from your arrival to its ending.
- **A post-game** beyond that ending. It is playable, but less tested and still being polished.

### Around Johto

| Ilex Forest | Goldenrod City | Burned Tower |
|:---:|:---:|:---:|
| <img src="docs/images/ilex-forest.png" width="270" alt="Walking through Ilex Forest"> | <img src="docs/images/goldenrod.png" width="270" alt="A street in Goldenrod City"> | <img src="docs/images/burned-tower.png" width="270" alt="Inside the Burned Tower"> |
| **Lake of Rage** | **Ice Path** | **Indigo Plateau** |
| <img src="docs/images/lake-of-rage.png" width="270" alt="By the Lake of Rage"> | <img src="docs/images/ice-path.png" width="270" alt="Beside a frozen pool in the Ice Path"> | <img src="docs/images/indigo-plateau.png" width="270" alt="In front of the League at the Indigo Plateau"> |

### Johto keeps its own time

A full day takes two hours of play. Here is New Bark Town as it goes by.

| Day | Evening | Night |
|:---:|:---:|:---:|
| <img src="docs/images/new-bark-day.png" width="270" alt="New Bark Town by day"> | <img src="docs/images/new-bark-evening.png" width="270" alt="New Bark Town in the evening"> | <img src="docs/images/new-bark-night.png" width="270" alt="New Bark Town at night"> |

## What isn't finished

- **Day and night:** the game has a clock, evening and night colors outdoors, and Eevee becomes Espeon or Umbreon by it. The wild Pokémon are the same at every hour.
- **Pokédex:** by our count, all of the first 251 Pokémon can be obtained in one save. We haven't yet done it in one play-through.

## Why we're making it

> ⚠️ **Story spoilers.** This is the idea the whole game is built on. If you want to be surprised, play first.

<details>
<summary>Show the story and the ethos</summary>

Pokémon Reclamation is a FireRed hack in which the Kanto Champion, robbed of their team by Team Rocket, rebuilds from nothing across Crystal's Johto to defeat their own stolen champion team, then returns home to a Kanto that finally fights for real, all the way to level 100.

| The night on the ship | Starting over |
|:---:|:---:|
| <img src="docs/images/theft.gif" width="400" alt="Executive Max of Team Rocket takes everything the player owns"> | <img src="docs/images/starter.gif" width="400" alt="Professor Elm gives the player a Cyndaquil"> |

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
git clone --recurse-submodules https://github.com/LouiOuigie/PokemonReclamation.git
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
