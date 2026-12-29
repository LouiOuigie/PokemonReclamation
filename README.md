# The website

A plain static site: no build step and no dependencies. Every path is relative, so it works at `louiouigie.github.io/PokemonReclamation/` and anywhere else.

To look at it locally, run `python3 -m http.server` in this folder and open <http://localhost:8000>. Opening `index.html` directly won't work, because browsers don't load scripts or the patch from `file://`.

| File | What it does |
|---|---|
| `index.html`, `style.css` | The page |
| `site.js` | Clips, moving water and the clock |
| `posters.js` | The missing-poster maker |
| `patcher.js`, `bps.js` | Checks the player's FireRed and patches it in their browser |
| `save.js` | Offers a finished file as a download |
| `patch/PokemonReclamation.bps` | The patch players get |

## For each release

Replace `patch/PokemonReclamation.bps` with the released one. Nothing else changes: the patch carries the checksums of FireRed and of the finished game, and the page refuses anything that doesn't match.

The site can't fetch the patch from the GitHub Release itself, because GitHub doesn't let other pages read release downloads.

## Where the pictures come from

Everything in `media/` is from the game: clips and screenshots from the emulator tool, and maps from `tools/reclamation.py render` with the water's own animation frames. `trailer.mp4` is cut from the same clips and maps, with the game's own music. The night colors are the ones in `game/src/field_tint.c`. If that table changes, change `TINTS` in `site.js` and `--night` in `style.css`.

The fonts are Dela Gothic One and Zen Maru Gothic, both under the SIL Open Font License (in `fonts/`).
