# Blackthorn City: a surfer can land behind the Gym's roof and seem frozen

Found by `mallow`, playing blind on `ecab1ebb8`; reproduced by the supervisor. Small; nobody is trapped and nothing is lost.

- **What happens:** the six cells (16,8) to (21,8), the top row of the Gym's roof, are walkable land with water behind them. A player surfing back from the Dragon's Den who presses DOWN there steps ashore behind the roof. Only the cap shows. Walking towards the water does nothing, so it looks like a freeze.
- **The way off:** face the water and press A for SURF (`behind-the-roof.png`), checked. `mallow` used Fly instead.
- **How it compares:** FireRed has the same thing behind a roof in Vermilion City, (11,14) to (15,14) (`compared.png`). In Blackthorn it lies beside the water every player crosses to and from the Den, so it is likelier to be met.
- **Smallest change:** make those six cells solid.
- Searched every map for small patches of land that only a surfer can reach (`supervisor-tools/hidden-land.py`). The rest of those looked at (Olivine, Cianwood, Route 27) are open grass where the player is in plain sight. Not every one on the list was looked at.
- **Fixed by the development session in `d666c51dc`, rechecked by the supervisor:** the row is solid; DOWN stops at the roof and the player surfs round it.
