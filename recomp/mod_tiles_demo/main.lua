-- Test only: what recomp/mod/main.lua will do itself once it adopts recomp/mod/tilesets.lua.
-- Loaded next to the pokemontbd mod by recomp/drivers/tiles.lua's set-up (see its header).
return function(mod)
  local Tilesets = require("mods.pokemontbd.tilesets")
  local PAIR, LEAGUE = "tbd_pallet_outdoor", "tbd_johto_league"
  Tilesets.install(mod, {
    -- FireRed's General and Pallet Town tilesets, with the metatiles the ROM hack appended.
    [PAIR] = { primary = "general", secondary = "pallet_town", animFrom = "pallet_outdoor" },
    -- A secondary tileset that is entirely the ROM hack's: its own tiles, palettes and metatiles.
    [LEAGUE] = { primary = "building", secondary = "johto_league" },
  })

  -- Route 35: the first map with a metatile the ROM hack added (0x2D9 at 9,32). Will's room.
  for id, record in pairs(require("mods.pokemontbd.tiles_demo_map")) do
    record.id = id
    mod.content.maps:register(id, record)
  end

  -- New Bark Town a second time, on the new pair, to compare with the one on FireRed's own pair.
  local town = {}
  for key, value in pairs(require("mods.pokemontbd.johto_maps").maps.FR_NEW_BARK_TOWN) do town[key] = value end
  town.id, town.pair, town.tileset = "FR_NEW_BARK_TBD", PAIR, nil
  town.objects, town.bgEvents, town.connections, town.warps, town.showMapName = {}, {}, {}, {}, 0
  mod.content.maps:register(town.id, town)

  mod.exports.Tilesets, mod.exports.PAIR, mod.exports.LEAGUE = Tilesets, PAIR, LEAGUE
  mod.exports.ROUTE, mod.exports.TOWN, mod.exports.ROOM = "FR_ROUTE35", town.id, "FR_JOHTO_LEAGUE_WILLS_ROOM"
end
