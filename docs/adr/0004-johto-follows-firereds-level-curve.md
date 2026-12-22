# The Johto campaign follows FireRed's level curve, not Crystal's

Crystal's levels climb slowly (Falkner's strongest is level 9, Clair's 40), which the project owner finds too shallow. The Johto campaign instead tracks FireRed's Gym levels, so each Johto Gym Leader's strongest Pokémon sits where the matching Kanto Leader's does:

| Gym | Crystal | Here |
|---|---|---|
| Falkner | 9 | 14 |
| Bugsy | 16 | 21 |
| Whitney | 20 | 24 |
| Morty | 25 | 29 |
| Chuck | 30 | 40 |
| Jasmine | 35 | 42 |
| Pryce | 31 | 45 |
| Clair | 40 | 50 |

Everything between two Gyms rises with them, so the player is not forced to grind: route and dungeon trainers, Gold and Silver, and wild Pokémon. Species, teams and moves otherwise stay Crystal's.

## Consequences

- Crystal's levels can no longer be copied in as they are. Each new area needs its trainer levels chosen against this table.
- Wild levels are Crystal's plus a per-map bonus kept in `LEVEL_BONUS` in the johto_encounters section of `tools/reclamation.py` (run as `tools/reclamation.py encounters`), so regenerating a table keeps the bonus. A new map needs an entry there.
- Up to Falkner the bonus is small at first (Route 29 unchanged, Route 30 +1, Route 31 and Sprout Tower +2) and trainers rise by 1 to 5 levels, most near the Gym.
- Chuck (40) and Jasmine (42) sit above the plain Kanto match: the project owner's choice on 2026-12-05, since the fifth Gym comes after the Lighthouse and the sea routes, where a team that battles every trainer reaches about 38.
- Mt. Mortar's first part (after Morty, before Chuck): trainers 29-30 in front and 32-35 in the hall, KIYO 36-38, wild Pokémon at Crystal's +14 (27-30): the agent's choice on 2026-12-14, for the project owner to review.
- Route 42, Route 43 and the Lake of Rage (before Pryce): trainers at Crystal's +15 (38-42), wild Pokémon at +20 (Crystal's wild levels there are low), and the RED GYARADOS at 42: the project owner's choice on 2026-12-05.
- Team Rocket's hideout under Mahogany: trainers at Crystal's +15 (grunts 31-34, scientists 35-39; the two executives 40-42, raised after the first play test so none is below 40); Pryce's Gym trainers at +13 (37-41); Pryce's ace PILOSWINE at 45 rather than 44, with the project owner's team (DEWGONG, CLOYSTER, SNEASEL, DELIBIRD, PILOSWINE): the project owner's choice on 2026-12-05.
- The Radio Tower takeover (after Pryce): ordinary trainers at Crystal's +16 (37-43), the executives 44-48 (the boss's ace HOUNDOOM 48, ADR 0009's proposed 48), Silver 44-47: the project owner's choice on 2026-12-06.
- Every Johto Gym Leader carries two healing items suited to their level (Potions of the right strength, FULL HEAL or FULL RESTORE): the project owner's choice on 2026-12-05.
- Route 46's three trainers are only reachable from the Blackthorn side, down Route 45. They kept Crystal's levels (13 to 17) until Route 45 was built; since 2026-12-07 they are at Crystal's +32 (45 to 49). Route 45's trainers are at Crystal's +20 (44 to 50): the project owner wanted both routes clearly below Clair (50 to 53), three under the +23 first tried, with unevolved Pokémon evolved where the level allows. Route 45's wild Pokémon are at +23, as Route 44's.
- Routes 27 and 26, after Clair on the way to the League: trainers at Crystal's +19 (49-55), under Victory Road's proposed 54-56 (ADR 0009); wild Pokémon at +18 (Tohjo Falls +26), 46-50: the project owner confirmed the trainer levels on 2026-12-08.
- Route 44 trainers at Crystal's +23 (46-50), the Ice Path's wild Pokémon at +24; Clair's Gym trainers at +15 (49-52, raised 2026-12-07); Clair 50-53 with KINGDRA 53 as the ace, sent out last (ADR 0009's proposed 53), the project owner's team: 2026-12-06. The Dragon's Den's trainers at +15 (48-52), its wild Pokémon at +23, the elder's DRATINI at level 30: 2026-12-07.
- The legendary Pokémon after the Radio Tower: Lugia, Suicune and the roaming RAIKOU and ENTEI at 50 (Crystal has all at 40 or 60); the Wise Trio at Crystal's +16 (48): the project owner's choice on 2026-12-06.
- After Pryce the curve climbs faster than FireRed's, up to a Johto League ending at Lance 63, so the Johto team nears the Stolen Party's levels before the Reclamation (ADR 0009, 2026-12-06).
- After the Reclamation: the Tin Tower's wild Pokémon at Crystal's +32 and evolved (RATICATE 52-56, HAUNTER 52-54), HO-OH at 70 as FireRed's Navel Rock has it: the agent's choice on 2026-12-16, for the project owner to review.
