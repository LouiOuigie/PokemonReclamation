# Keep FireRed's save layout so saves stay editable in PKHeX

Saves from the hack must keep opening in PKHeX, which reads a FireRed save at fixed positions. So nothing the hack adds may change the size of the save blocks or move any existing field: new data goes only into space the original game left unused. The Theft's stolen party and bag already live in such space, and trainers beyond the original 768 record their defeat in `SaveBlock1.extraTrainerFlags` (64 formerly unused bytes) instead of a longer event-flag array, which would have shifted the Pokédex copies and event variables stored after it.

## Consequences

- From v1.0.0 on, players keep their saves between releases (issue #114). So a flag, variable, item, species, move, trainer or map number that has shipped is never moved or reused, and a new map goes at the end of its group.
- Build-time checks fail if `SaveBlock1` or `SaveBlock2` change size (`src/theft.c`).
- Unused save space is finite and now mostly spoken for; each new piece of saved state has to be budgeted against what is left (a few bytes in `SaveBlock1`, about 360 in `SaveBlock2`, plus the remaining unused event flags and variables).
- Trainer ids stay below 1024 because the battle engine reserves 0x400 as a special id; raising that limit means moving the special id, not growing the save.
- PKHeX cannot see hack-specific data (the Stolen Party, Johto trainer flags), and it reports Johto-caught Pokémon as illegal because their met locations are unknown to it.
