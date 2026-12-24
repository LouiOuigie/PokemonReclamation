# Preserve v1 saves across updates

Every v1 update must load earlier v1 in-game saves directly. Keeping saves editable in PKHeX is useful when practical. It is optional, even in v1.

We currently keep FireRed's save block sizes and field positions and put new data in unused space. The Theft's stolen party and bag already live in such space, and trainers beyond the original 768 record their defeat in `SaveBlock1.extraTrainerFlags` (64 formerly unused bytes) instead of a longer event-flag array, which would have shifted the Pokédex copies and event variables stored after it.

## Version boundary

A change that breaks v1 save compatibility belongs in v2 at the earliest. If a future major version changes the layout incompatibly, ship a save converter with the patch in GitHub Releases. Document the supported inputs and test converting a copy, loading it, playing on, saving and continuing.

Importing original FireRed (USA) 1.0 saves directly is a benefit of the current layout. Future major versions may change that layout. Revisit PKHeX support then too.

## Consequences

- Throughout v1, players keep their saves between releases (issue #114). So a flag, variable, item, species, move, trainer or map number that has shipped is never moved or reused, and a new map goes at the end of its group.
- Build-time checks fail if `SaveBlock1` or `SaveBlock2` change size (`src/theft.c`).
- Unused save space is finite and now mostly spoken for; each new piece of saved state has to be budgeted against what is left (a few bytes in `SaveBlock1`, about 360 in `SaveBlock2`, plus the remaining unused event flags and variables).
- Trainer ids stay below 1024 because the battle engine reserves 0x400 as a special id; raising that limit means moving the special id, not growing the save.
- PKHeX cannot see hack-specific data (the Stolen Party, Johto trainer flags), and it reports Johto-caught Pokémon as illegal because their met locations are unknown to it.
