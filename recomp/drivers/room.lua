-- First look at the test room: new game, where things stand, a screenshot.
local U = require("tests.drivers.util")
local F = require("tests.drivers.em_fa_util")
local S = F.new("room", os.getenv("POKEPORT_SHOT_DIR"))
return function(game)
  for _ = 1, 900 do if game.phase == "boot" and game.boot then break end U.wait(1) end
  game:_handleBootAction({ action = "new_game", name = "LOUIE", gender = 0 })
  U.wait(60); F.settle(game, 600)
  local s = game.session
  print("ROOM map", s.map, s.x, s.y, "party", #s.party, s.party[1] and s.party[1].nickname, "money", s.money)
  S.still(game, "room.png")
  S.finish()
end
