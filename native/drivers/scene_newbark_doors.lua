-- scene: newbark-doors
-- Every door and edge around New Bark Town (game/data/maps/NewBarkTown*, Route29,
-- Route29_Route46Gate, Route46): in and out by walking, with the arrival tile, the
-- map name popup, the map's music and a picture inside each.
-- Starts: two new games.
--   before  `elmslab` with no Pokemon yet (Gold still at home): the four houses,
--           Gold's upstairs and the people there.
--   after   `elmslab` advanced past the errand, with the lab's scene set to 5 by
--           the driver (not progression): the houses again where they changed,
--           west along Route 29, the Route 46 gate, Route 46 and back, Cherrygrove
--           and back; last, Route 27's side of the town (the sea, A at it).
-- Not covered: the lab's own door (scene_elms_lab), wild battles (switched off),
-- Route 27 itself (it needs SURF), Route 46 beyond the gate's doors.
-- Run: tools/native.py run scene_newbark_doors     Look: tools/native.py sheet .tbd/native/scene_newbark_doors
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_newbark_doors")
  local Player = require("src.core.game3.player")
  local Warp = require("src.core.game3.warp")
  local Encounters = require("src.core.game3.encounters")
  local Collision = require("src.core.game3.collision")
  local Audio = require("src.core.game3.audio")
  local MapNamePopup = require("src.ui.game3.map_name_popup")
  local Objects = require("src.core.game3.objects")

  os.execute(('rm -f "%s"/[0-9]*.png "%s"/stuck*.png'):format(os.getenv("POKEPORT_SHOT_DIR"), os.getenv("POKEPORT_SHOT_DIR")))
  if not L.boot("new") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  L.tbd().DayNight.override = 12
  Encounters.onStep = function() return nil end

  local shots = 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%03d-%s.png"):format(shots, name))
  end
  local function sess() return L.session() end
  local function song() local c = Audio.currentSong() return tonumber(type(c) == "table" and c.id or c) end

  -- After a warp or a map's edge: the tile, the name popup (nil: none) and the song.
  local function arrive(label, map, x, y, popup, music)
    L.settle()
    local shown = MapNamePopup.isActive() and tostring(MapNamePopup._name) or nil
    for _ = 1, 12 do if song() == C.songs[music] then break end L.wait(30) end -- the old song fades out
    L.wait(50)
    L.check(sess().map == map and Player.cellX == x and Player.cellY == y,
      ("%s: at %s (expected %s %d,%d)"):format(label, L.where(), map, x, y))
    L.check(shown == popup, ("%s: map name popup %s (expected %s)"):format(label, tostring(shown), tostring(popup)))
    L.check(song() == C.songs[music], ("%s: plays %s: song %s"):format(label, music, tostring(song())))
  end

  -- One step through a door, with a picture taken while the warp runs.
  local function through(direction, picture)
    local map = sess().map
    for _ = 1, 60 do
      if Warp.isBusy() or sess().map ~= map then break end
      game.input.state[direction] = true
      L.wait(1)
    end
    game.input.state[direction] = false
    if picture then L.wait(10) shot(picture) end
    for _ = 1, 900 do if not Warp.isBusy() and sess().map ~= map then break end L.wait(1) end
    L.check(sess().map ~= map, ("the step %s leads off %s: %s"):format(direction, map, L.where()))
  end

  -- Face `direction` from x,y, press A and read to the end.
  local function talk(x, y, direction, needles, label)
    if not L.check(L.goTo(x, y) == "there", label .. ": reached " .. x .. "," .. y) then return end
    L.face(direction)
    L.wait(6)
    L.lines()
    L.tap("a")
    L.wait(6)
    local page = 0
    L.throughPages(function() return not L.event() end, "a", function()
      page = page + 1
      if page == 1 then shot(label) end
    end, 3000)
    L.saidInOrder(L.lines(), needles, label)
  end

  -- Talk to the person whose graphics stand at (or wander near) a spot.
  local function talkTo(localId, needles, label)
    for _ = 1, 20 do
      local o = Objects._byId[localId]
      if not o or o.hidden or not o.visible then break end
      for _, d in ipairs({ { 0, 1, "up" }, { -1, 0, "right" }, { 1, 0, "left" }, { 0, -1, "down" } }) do
        local x, y = o.cellX + d[1], o.cellY + d[2]
        if L.goTo(x, y, true) == "there" and o.cellX + d[1] == Player.cellX and o.cellY + d[2] == Player.cellY and not o.moving then
          L.face(d[3])
          if o.cellX + d[1] == Player.cellX and o.cellY + d[2] == Player.cellY and not o.moving then return talk(x, y, d[3], needles, label) end
        end
      end
      L.wait(60)
    end
    L.check(false, label .. ": could not reach object " .. localId)
  end

  local TOWN = "FR_NEW_BARK_TOWN"
  local G1, G2 = "FR_NEW_BARK_TOWN_GOLDS_HOUSE_1F", "FR_NEW_BARK_TOWN_GOLDS_HOUSE_2F"
  local ELMS = "FR_NEW_BARK_TOWN_ELMS_HOUSE"
  local NEIGHBOR = "FR_NEW_BARK_TOWN_NEIGHBORS_HOUSE"

  -- In at the town's door (x, y), arriving on the mat (ix, iy); inside(); out again.
  local function house(tag, x, y, map, ix, iy, inside)
    if not L.check(L.goTo(x, y + 1) == "there", tag .. ": reached the door: " .. L.where()) then return end
    through("up", tag .. "-door")
    arrive(tag .. " in", map, ix, iy, nil, "MUS_NEW_BARK_TOWN")
    shot(tag .. "-inside")
    if inside then inside() end
    L.check(L.goTo(ix, iy) == "there", tag .. ": back on the mat: " .. L.where())
    through("down")
    arrive(tag .. " out", TOWN, x, y + 1, "NEW BARK TOWN", "MUS_NEW_BARK_TOWN")
    shot(tag .. "-outside")
  end

  ------------------------------------------------------------------ before the starter
  L.tbd().startElmsLab()
  L.wait(30)
  L.through(function() return not L.event() end, "a")
  L.goTo(6, 12)
  through("down")
  arrive("out of the lab", TOWN, 6, 8, "NEW BARK TOWN", "MUS_NEW_BARK_TOWN")
  shot("town")

  house("golds-house", 14, 7, G1, 4, 8, function()
    talk(8, 5, "up", { "You must be the one", "gets his very first", "sat still all morning." }, "gold-mom-before")
    talkTo(2, { "GOLD: Hey, you're the one who", "I'm GOLD.", "hurry up, okay?" }, "gold-at-home")
    -- the stairs up and down again
    L.goTo(9, 2)
    through("right", "stairs-up")
    arrive("upstairs", G2, 10, 2, nil, "MUS_NEW_BARK_TOWN")
    shot("golds-room")
    talk(1, 2, "up", { "It's GOLD's PC." }, "gold-pc")
    -- the stairs down go left: onto the mat, then left
    L.check(L.goTo(10, 2) == "there", "upstairs: on the stairs' mat: " .. L.where())
    through("left", "stairs-down")
    arrive("downstairs", G1, 10, 2, nil, "MUS_NEW_BARK_TOWN")
    shot("downstairs")
  end)
  house("neighbors-house", 6, 15, NEIGHBOR, 4, 7, function()
    talk(3, 3, "left", { "PIKACHU is an evolved", "I wish I could be a researcher" }, "neighbors-daughter")
  end)
  house("elms-house", 14, 15, ELMS, 4, 8, function()
    talk(11, 2, "up", { "Where do they come from?", "research papers." }, "elms-papers")
  end)

  ------------------------------------------------------------------ after the errand
  L.tbd().freshGame()
  for _ = 1, 4000 do if game.phase == "field" and #sess().party == 0 then break end L.wait(1) end
  L.wait(30)
  L.tbd().startAfterErrand(0)
  ctx.setVar("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB", 5)
  ctx.setVar("VAR_MAP_SCENE_CHERRYGROVE_CITY", 2)
  ctx.setFlag("FLAG_HIDE_ELMS_LAB_OFFICER", true)
  ctx.setFlag("FLAG_HIDE_CHERRYGROVE_CITY_SILVER", true)
  ctx.setFlag("FLAG_GOT_MYSTERY_EGG", false)
  require("src.core.game3.map").load(nil, game, TOWN, { x = 14, y = 8, facing = "down" })
  L.settle()
  L.wait(60)

  house("golds-house-after", 14, 7, G1, 4, 8, function()
    L.check(not Objects._byId[2] or not Objects._byId[2].visible or Objects._byId[2].hidden, "Gold is no longer at home")
    talk(8, 5, "up", { "My son GOLD set off", "feel free to look around." }, "gold-mom-after")
  end)

  -- west: Route 29
  L.goTo(0, 8)
  L.step("left")
  arrive("west of New Bark", "FR_ROUTE_29", 59, 12, "ROUTE 29", "MUS_ROUTE29")
  shot("route-29")

  -- the gate to Route 46. In from each of Route 29's two door tiles. North, only
  -- (4, 1) can be walked into ((5, 1) is solid in the layout, as in FireRed's own
  -- gates); back from each of Route 46's two door tiles.
  local GATE, R46 = "FR_ROUTE_29_ROUTE_46GATE", "FR_ROUTE_46"
  for i = 0, 1 do
    local tag = "gate-door-" .. (i + 1)
    L.check(L.goTo(26 + i, 6) == "there", tag .. ": below the gate's door: " .. L.where())
    through("up", tag)
    arrive(tag .. " in", GATE, 4, 9, nil, "MUS_ROUTE29")
    shot(tag .. "-inside")
    if i == 0 then
      -- the officer stands behind the counter: talked to across it
      talk(3, 5, "left", { "You can't climb ledges.", "take a shortcut." }, "gate-officer")
      talkTo(2, { "Different kinds of POKéMON appear", "have to look everywhere." }, "gate-youngster")
    end
    L.check(L.goTo(4, 2) == "there", tag .. ": below the north door: " .. L.where())
    through("up", tag .. "-north")
    arrive(tag .. " to Route 46", R46, 7, 33, "ROUTE 46", "MUS_ROUTE36")
    shot(tag .. "-route-46")
    L.step("up")
    L.check(sess().map == R46 and Player.cellY == 32, tag .. ": a step onto Route 46: " .. L.where())
    if i == 1 then L.step("right") end
    L.check(Player.cellX == 7 + i, tag .. ": above Route 46's door: " .. L.where())
    through("down")
    -- (4, 1) is a non-animated door, walked out of one tile down; (5, 1) is plain
    -- solid wall in FireRed's tileset, so Route 46's east door leaves the player on it
    arrive(tag .. " back in", GATE, 4 + i, i == 0 and 2 or 1, nil, "MUS_ROUTE29")
    shot(tag .. "-back-inside")
    -- only (4, 9) has the south arrow's behaviour; (5, 9)'s warp never fires, as in FireRed
    L.check(L.goTo(4, 9) == "there", tag .. ": at the south door: " .. L.where())
    through("down")
    arrive(tag .. " out", "FR_ROUTE_29", 26, 6, "ROUTE 29", "MUS_ROUTE29")
    shot(tag .. "-out")
  end

  -- west: Cherrygrove, and back to New Bark
  L.check(L.goTo(0, 10) == "there", "at Route 29's west end: " .. L.where())
  L.step("left")
  arrive("west of Route 29", "FR_CHERRYGROVE_CITY", 41, 14, "CHERRYGROVE CITY", "MUS_CHERRYGROVE_CITY")
  shot("cherrygrove")
  L.step("right")
  arrive("east of Cherrygrove", "FR_ROUTE_29", 0, 10, "ROUTE 29", "MUS_ROUTE29")
  L.check(L.goTo(59, 12) == "there", "at Route 29's east end: " .. L.where())
  L.step("right")
  arrive("east of Route 29", TOWN, 0, 8, "NEW BARK TOWN", "MUS_NEW_BARK_TOWN")
  shot("home")

  -- Route 27's side: the sea. No land tile of the town's east edge can be walked to.
  do
    local seen, queue, head, maxX, shore = {}, { { Player.cellX, Player.cellY } }, 1, 0, nil
    local DIRS = { { "up", 0, -1 }, { "down", 0, 1 }, { "left", -1, 0 }, { "right", 1, 0 } }
    seen[Player.cellY * 1024 + Player.cellX] = true
    while queue[head] do
      local x, y = queue[head][1], queue[head][2]
      head = head + 1
      if x > maxX then maxX = x end
      for _, d in ipairs(DIRS) do
        local nx, ny = x + d[2], y + d[3]
        if Collision.inBounds(nx, ny) then
          if d[1] == "right" and Collision.isSurfable(Collision.behavior(nx, ny) or 0) and (not shore or x > shore[1]) then shore = { x, y } end
          if not seen[ny * 1024 + nx] and Collision.canEnter(game, nx, ny, { fromX = x, fromY = y, dir = d[1], elevation = Player.currentElevation }) then
            seen[ny * 1024 + nx] = true
            queue[#queue + 1] = { nx, ny }
          end
        end
      end
    end
    L.check(Collision.inBounds(maxX + 1, 0), ("east: on foot the town ends at x %d, short of the map's east edge"):format(maxX))
    if L.check(shore ~= nil, "east: there is a shore") then
      L.goTo(shore[1], shore[2])
      L.face("right")
      L.wait(6)
      L.tap("a")
      L.wait(20)
      L.check(not L.event(), "east: A at the water offers nothing without SURF")
      L.check(not L.step("right"), "east: the water cannot be walked onto: " .. L.where())
      shot("east-shore")
    end
  end
  L.finish()
end
