# Generators and the music converter live outside reclamation.py

On 2026-12-01 the project owner asked for one tool program, `tools/reclamation.py`, instead of many scripts. By 2026-12-04 it had grown to about 6,500 lines. A scan found almost no repeated code (three five-line repeats), so the size came from two parts with lives of their own. The map and art generators were 42% of the file and are temporary: ADR 0005 deletes each area's generator once the area is accepted. The Crystal music converter was 22%, is finished, and needs nothing from the rest of the file except one type name. Agents re-read the big file over and over: one transcript count found 126 greps and about 175 partial reads of it.

On 2026-12-04 the project owner chose to split along those two seams only:

- `tools/reclamation.py` keeps every command and everything they share: building, maps, the emulator, checks, renders and lookups (about 2,400 lines).
- `tools/gen/AREA.py` holds one area's generators (`ruins`, `ilex`, `route34`, `goldenrod`). `tools/gen/common.py` holds what they share.
- `tools/crystal_music.py` holds the `music` command.

`reclamation.py` is still the only program you run. It registers itself as the module `reclamation`, so the other files `from reclamation import ...`, and it loads them only when `gen` or `music` runs.

## Considered Options

- **Keep one file**: the easiest to search, but most of it is code that a given task never touches.
- **Split along proven seams** (chosen): the dependency map showed the music converter uses only `Json`, and the generators use about a dozen core helpers.
- **Split the core too** (build, emulator, maps): not yet. Its parts call each other, and the boundaries between them are not proven.

## Consequences

- When an area is accepted, delete its `tools/gen/AREA.py` file and its `GENERATORS` entries. Also delete anything in `gen/common.py` that no generator uses any more.
- New commands still go in `reclamation.py`. A new file needs the same evidence: code that changes on its own, with few links to the rest.
- During the split, 124 lines that no command could reach were deleted: leftovers of Route 29, Violet City, Sprout Tower and Slowpoke Well, and the cave-tile table. The Sprout Tower tile drawing code (about 170 lines) became a list of its metatile names, because Goldenrod Gym only needs the names.
