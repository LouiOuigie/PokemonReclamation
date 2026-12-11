-- Can the engine's own script machine run a ROM hack script with flags and a jump to another
-- script by name? (If so, most of the ROM hack's scripts can be carried over as they are
-- written, instead of being translated into the mod's staged rows.)
-- Run: recomp/run.sh scriptprobe
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "scriptprobe")
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  L.tbd().DayNight.override = 12
  -- The town sign at 10,10 gets the probe's script.
  for _, sign in ipairs(game.data.maps.FR_NEW_BARK_TOWN.bgEvents) do
    if sign.x == 10 and sign.y == 10 then sign.scriptKey = "TBD_Probe_Sign" end
  end
  pcall(Map.load, nil, game, "FR_NEW_BARK_TOWN", { x = 10, y = 11, facing = "up" })
  L.wait(90)
  L.face("up")
  for i, expect in ipairs({ "The first reading.", "Read before: the flag was set." }) do
    L.wait(30)
    L.lines()
    L.tap("a")
    L.through(function() return require("src.ui.game3.message").isOpen() end, "a", 120, true)
    L.through(function() return true end)
    local lines = L.lines()
    L.check(L.said(lines, expect), ("reading %d: %s"):format(i, table.concat(lines, " | ")))
  end
  L.finish()
end
