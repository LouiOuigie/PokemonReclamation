# Goldenrod's Game Corner: the coin clerk says "Welcome to ROCKET GAME CORNER!"

Found by `myrtle`, playing blind on `9d16f6282` (`myrtle-265934.png`).

- Cause, from the files: in `game/data/maps/GoldenrodCity_GameCorner/map.json` the clerk uses Celadon's `CeladonCity_GameCorner_EventScript_CoinsClerk`, whose greeting names Celadon's shop.
- Effect: one wrong name, and a misleading one, as Team Rocket is Johto's villain. Coins are sold correctly.
- The other scripts Johto borrows from Kanto towns (slot machines, a television, a vending machine, a bicycle, the Name Rater) are neutral; their lines were read, except the machines'.
- **Fixed by the development session in `7f6b459b1`, rechecked by the supervisor:** "Welcome to the GAME CORNER!", and the coin menu opens (`after-fix.png`).
