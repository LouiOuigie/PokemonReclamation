# Finished maps are data; only maps still being play-tested are generated

Most Johto maps were first written by generators in `tools/reclamation.py` (`reclamation.py gen NAME`), and `reclamation.py gen check` ran every generator twice to prove the committed files match what the code produces. By December 2026 that held about 4,400 lines of generator code in place for areas nobody was changing anymore, while Goldenrod's events were written by an untracked scratch builder whose output was treated as the source of truth. The two rules contradicted each other. On 2026-12-04 the project owner chose: once an area is accepted in play-testing, its committed files (`map.json`, `map.bin`, tilesets, sprites) are the source of truth and its generator is deleted. Git history keeps the old code.

## Considered Options

- **Keep every map regenerable**: every generator stays and Goldenrod's scratch builders move into `reclamation.py` so `gen check` covers them. Safest against drift, but carries code that is never run.
- **Delete generators once an area is accepted** (chosen): `gen check` covers only areas still under change.

## Consequences

- On 2026-12-04 the generators for Ilex Forest, Route 34, Goldenrod (city, Gym, Game Corner, Whitney's sprite) and the Ruins of Alph (tiles, map, puzzle art and screen) were kept; 22 others (New Bark Town to Azalea, Sprout Tower, Slowpoke Well, Union Cave, Routes 29–33 and 46, the Elm, rival, Falkner, Bugsy and Farfetch'd sprites) were deleted, with 1,377 lines of helpers only they used.
- A later change to a finished area is made to its files directly (by hand, a one-off script, or a generator brought back from git history for that change).
- When an area is accepted, delete its generator and anything only it used in the same change.
