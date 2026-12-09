-- New Bark Town and Route 29 on the native runtime (ADR 0011's second experiment):
-- out of the test room's door into New Bark Town, its walls, a person, a sign,
-- west onto Route 29 and back, and home through the door of Gold's house.
-- Run: recomp/run.sh newbark
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "newbark")
  if not L.boot("new") then return L.finish() end
  local Player = require("src.core.game3.player")
  local tbd = L.tbd()
  local function at(map, x, y)
    return L.session().map == map and Player.cellX == x and Player.cellY == y
  end
  local function where() return ("%s %d,%d"):format(tostring(L.session().map), Player.cellX, Player.cellY) end
  -- One step that is expected to be refused.
  local function blocked(direction, what)
    local x, y = Player.cellX, Player.cellY
    L.face(direction)
    game.input.state[direction] = true
    L.wait(24)
    game.input.state[direction] = false
    L.wait(20)
    L.check(Player.cellX == x and Player.cellY == y, what .. " is solid")
  end
  local Message = require("src.ui.game3.message")
  local function read(needle, label, picture)
    L.tap("a")
    if picture then -- the text box as the player sees it, once the first page is typed
      L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 300, true)
      L.shot(picture)
    end
    L.through(function() return true end)
    local lines = L.lines()
    if not L.check(L.said(lines, needle), label) then
      for _, line in ipairs(lines) do L.note("said: " .. line:gsub("\n", " / ")) end
    end
  end

  -- Out of the Pokemon Center: the debug door to New Bark Town.
  L.walk("down", 2)
  for _ = 1, 200 do -- the exit mat: keep walking down to leave
    if L.session().map ~= tbd.ROOM then break end
    game.input.state.down = true
    L.wait(1)
  end
  game.input.state.down = false
  L.through(function() return true end)
  L.wait(60)
  if not L.check(at("FR_NEW_BARK_TOWN", 14, 8), "out of the door of Gold's house: " .. where()) then
    L.shot("stuck.png")
    return L.finish()
  end
  L.lines()
  L.shot("01-new-bark-town.png")

  L.walk("right", 1)
  blocked("up", "Gold's house")
  L.walk("left", 1)

  -- The town sign at 10,10, read from below.
  L.walk("down", 3)
  L.walk("left", 4)
  L.check(at("FR_NEW_BARK_TOWN", 10, 11), "below the town sign: " .. where())
  L.face("up")
  read("NEW BARK TOWN", "the town sign", "02-town-sign.png")

  -- The teacher at 8,9, from her right.
  L.walk("left", 1)
  L.walk("up", 2)
  L.check(at("FR_NEW_BARK_TOWN", 9, 9), "beside the teacher: " .. where())
  L.face("left")
  read("It's dangerous to go out without", "the teacher's warning", "02b-teacher.png")

  -- West along the lane onto Route 29, and back.
  L.walk("up", 1)
  L.walk("left", 9)
  L.check(at("FR_NEW_BARK_TOWN", 0, 8), "at the town's west edge: " .. where())
  L.shot("03-west-edge.png")
  L.walk("left", 3)
  L.check(L.session().map == "FR_ROUTE29", "walked onto Route 29: " .. where())
  L.wait(30)
  L.shot("04-route29.png")
  L.walk("left", 4)
  L.shot("05-route29-further.png")
  L.walk("right", 8)
  L.check(L.session().map == "FR_NEW_BARK_TOWN", "and back into New Bark Town: " .. where())

  -- The pond (x 20 to 23) is water: walking east along the lane stops at its bank.
  L.walkToWall("right")
  L.check(Player.cellX <= 19 and Player.cellX >= 15, "the pond stops the player: " .. where())
  L.shot("06-pond.png")
  L.finish()
end
