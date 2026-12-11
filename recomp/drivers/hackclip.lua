-- A clip, with sound, of the ROM hack's own ROM on the native engine (the symbol-driven
-- import, no mod): New Bark Town with the hack's song played by the engine's own GBA
-- synthesiser, into Gold's house and out, west onto Route 29.
-- Run: recomp/hackimport.sh hackclip
local record = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/rec.lua")
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "hackclip")
  record(game, L)
  local U = require("tests.drivers.util")
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  for _ = 1, 900 do if game.phase == "boot" and game.boot then break end U.wait(1) end
  game:_handleBootAction({ action = "new_game", name = "LOUIE", gender = 0 })
  for _ = 1, 4000 do if game.phase == "field" then break end U.wait(1) end
  L.wait(60)
  L.through(function() return true end, "a", 600)
  local function where() return ("%s %d,%d"):format(tostring(L.session().map), Player.cellX, Player.cellY) end
  pcall(Map.load, nil, game, "FR_NEW_BARK_TOWN", { x = 14, y = 9, facing = "down" })
  L.wait(60)
  L.clip("hack")
  L.wait(420) -- the town's name and its song
  L.walk("up", 1)
  game.input.state.up = true
  for _ = 1, 200 do
    if L.session().map ~= "FR_NEW_BARK_TOWN" then break end
    L.wait(1)
  end
  game.input.state.up = false
  L.through(function() return true end)
  L.wait(120)
  L.check(L.session().map == "FR_NEW_BARK_TOWN_GOLDS_HOUSE_1F", "into Gold's house: " .. where())
  game.input.state.down = true
  for _ = 1, 200 do
    if L.session().map == "FR_NEW_BARK_TOWN" then break end
    L.wait(1)
  end
  game.input.state.down = false
  L.through(function() return true end)
  L.wait(90)
  L.check(L.session().map == "FR_NEW_BARK_TOWN", "and out again: " .. where())
  L.walk("left", 16)
  L.check(L.session().map == "FR_ROUTE_29", "west onto Route 29: " .. where())
  L.walk("left", 3)
  L.wait(360)
  L.clipEnd()
  L.finish()
end
