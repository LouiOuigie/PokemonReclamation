-- probe (temporary)
local root = os.getenv("TBD_ROOT")
return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "probe")
  local RegionMap = require("src.ui.game3.region_map")
  local RE = require("src.import.gba.region_map_extract")
  if not L.startScenario("victoryroad") then return L.finish() end
  local ok, err = pcall(function()
    RegionMap.show({ mode = "fly", session = L.session(), onPick = function(sym) print("NOTE picked " .. tostring(sym)) end })
    L.wait(120)
    L.shot("01-fly.png")
    for _, t in ipairs(RegionMap.flyTargets()) do print("NOTE target " .. t.sec .. " " .. t.x .. "," .. t.y) end
    local n = 0 for k in pairs(RE.LAYOUTS) do n = n + 1 print("NOTE layout " .. tostring(k)) end
    print("NOTE region " .. tostring(RegionMap.state().selectedRegion))
    RegionMap.close()
    L.wait(30)
    RegionMap.show({ mode = "normal", session = L.session() })
    L.wait(120)
    L.shot("02-map.png")
    RegionMap.close()
  end)
  print("NOTE " .. tostring(ok) .. " " .. tostring(err))
  local def = game.data.maps[L.session().map]
  print("NOTE mapsec " .. tostring(def.regionMapSectionId))
  L.finish()
end
