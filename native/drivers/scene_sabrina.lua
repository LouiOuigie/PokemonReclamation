-- scene: sabrina
-- phases: meet after
-- Starts: `scenario whirlislands` (Cianwood). meet = surf to Route 41, calm a
-- whirlpool (without the badge, answering NO, then YES), into the Whirl Islands
-- and to the landing before Lugia's chamber, SABRINA's scene from three of its
-- cells, then save; after = CONTINUE.
-- Not covered: LUGIA itself (not this scene), the party menu's WHIRLPOOL (not
-- ported), the other island caves.
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_sabrina-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Map = require("src.core.game3.map")
  local Collision = require("src.core.game3.collision")
  local Battle = require("src.core.game3.battle")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local Fade = require("src.ui.game3.fade")
  local ctx, C

  local shotN = 0
  os.execute(('rm -rf "%s/%s" && mkdir -p "%s/%s"'):format(os.getenv("POKEPORT_SHOT_DIR"), phase, os.getenv("POKEPORT_SHOT_DIR"), phase))
  local function shot(name)
    shotN = shotN + 1
    L.shot(("%s/%03d-%s.png"):format(phase, shotN, name))
  end
  -- Through text until the game waits for the player; a picture of every page
  -- and of the black of a fade. Returns what was said.
  local function scene(label, answer)
    local n, calm, black = 0, 0, false
    for _ = 1, 20000 do
      if Battle.isActive() then
        L.note(label .. ": a battle on the way, won")
        L.winBattle()
        calm = 0
      elseif Message.isOpen() or Choice.isOpen() then
        L.throughPages(function() return not (Message.isOpen() or Choice.isOpen()) end, answer or "a",
          function() n = n + 1 shot(label .. "-" .. n) end, 5000, true)
        calm = 0
      elseif L.event() or L.busy() then
        if not black and Fade.isActive() then
          black = true
          L.wait(20)
          shot(label .. "-fade")
        end
        L.wait(1)
        calm = 0
      else
        L.wait(1)
        calm = calm + 1
        if calm >= 30 then break end
      end
    end
    local text = (table.concat(L.lines(), " | "):gsub("\n", " "))
    L.note(label .. ": " .. text)
    return text
  end
  local function talk(direction)
    L.face(direction)
    L.wait(8)
    L.tap("a")
    L.wait(20)
  end
  local function surfed(label)
    local said = scene(label)
    for _ = 1, 600 do if Player.surfing and not L.busy() then break end L.wait(1) end
    L.wait(20)
    return said
  end
  -- L.goTo through whatever a swimmer or cave trainer starts on the way
  local function travel(x, y)
    for _ = 1, 8 do
      local how = L.goTo(x, y)
      if how ~= "event" then return how end
      scene("on-the-way")
    end
  end
  -- To x,y over land and water as a player would: A at the shore to SURF again,
  -- a step onto land to get off. L.goTo keeps to one of the two.
  local function voyage(tx, ty)
    local DIRS = { { "up", 0, -1 }, { "down", 0, 1 }, { "left", -1, 0 }, { "right", 1, 0 } }
    local function water(x, y) return Collision.isSurfable(Collision.behavior(x, y) or 0) end
    local blocked = {}
    local function firstStep()
      local sx, sy = Player.cellX, Player.cellY
      local from, queue, head = { [sy * 1024 + sx] = "" }, { { sx, sy } }, 1
      while queue[head] do
        local x, y = queue[head][1], queue[head][2]
        head = head + 1
        for _, d in ipairs(DIRS) do
          local nx, ny = x + d[2], y + d[3]
          local k = ny * 1024 + nx
          local target = nx == tx and ny == ty
          if from[k] == nil and not blocked[k] and Collision.inBounds(nx, ny) and (target or not Collision._warps[k])
            and (water(nx, ny) or Collision.isWalkable(nx, ny)) then
            from[k] = from[y * 1024 + x] ~= "" and from[y * 1024 + x] or d[1]
            if target then return from[k] end
            queue[#queue + 1] = { nx, ny }
          end
        end
      end
    end
    local map = L.session().map
    for _ = 1, 300 do
      if L.session().map ~= map then return "map" end
      if Player.cellX == tx and Player.cellY == ty then return "there" end
      if L.event() then
        scene("on-the-way")
      else
        local direction = firstStep()
        if not direction then break end
        local d = ({ up = { 0, -1 }, down = { 0, 1 }, left = { -1, 0 }, right = { 1, 0 } })[direction]
        local nx, ny = Player.cellX + d[1], Player.cellY + d[2]
        if water(nx, ny) and not Player.surfing then
          talk(direction)
          surfed("surf-on-the-way")
          if not Player.surfing then blocked[ny * 1024 + nx] = true end
        elseif not L.step(direction) and not L.event() then
          blocked[ny * 1024 + nx] = true
        end
        for _ = 1, 120 do if not L.busy() then break end L.wait(1) end
      end
    end
    L.note("voyage stopped at " .. L.where())
  end
  local function has(text, needle) return L.check(text:find(needle, 1, true) ~= nil, "said: " .. needle) end
  local function warpTo(map, x, y, facing, surfing)
    Map.load(nil, game, map, { x = x, y = y, facing = facing or "up" })
    L.repel()
    L.wait(50)
  end
  local function present(gfx)
    for _, o in pairs(Objects._byId) do
      if o.graphicsId == C.event_objects[gfx] and not o.hidden and not o.invisible and o.visible ~= false then return o end
    end
  end
  local SABRINA_LINES = { "SABRINA: …LOUIE.", "I am surprised to see you out here.", "I foresaw a great many things…",
    "Since you defeated me, I have been", "I set out to strengthen my psychic", "Then something called to me from",
    "A mind sleeps beyond that opening.", "And you… The POKéMON at your side", "Hmm… I see. Keep your secrets.",
    "The next time we meet, LOUIE,", "defeated.", "SABRINA vanished!" }
  -- the scene, started by standing on the cell the player has just stepped to
  local function sabrina(tag, where, herAt, facing, herFacing)
    local her, me
    L.check(L.event(), tag .. ": the scene begins on the landing (" .. L.where() .. ")")
    for _ = 1, 600 do
      if Message.isOpen() then break end
      L.wait(1)
    end
    local s = present("OBJ_EVENT_GFX_SABRINA")
    if L.check(s ~= nil, tag .. ": SABRINA is there") then her = s.cellX .. "," .. s.cellY .. " " .. s.facing end
    me = Player.cellX .. "," .. Player.cellY .. " " .. Player.facing
    L.check(her == herAt .. " " .. herFacing and me == where .. " " .. facing, ("%s: she %s, the player %s"):format(tag, tostring(her), me))
    local text = scene(tag)
    local from = 1
    for _, needle in ipairs(SABRINA_LINES) do
      local at = text:find(needle, from, true)
      L.check(at ~= nil, tag .. " said, in order: " .. needle)
      if at then from = at + #needle end
    end
    L.check(present("OBJ_EVENT_GFX_SABRINA") == nil and ctx.var("VAR_MAP_SCENE_WHIRL_ISLANDS_B2F") == 1, tag .. ": she is gone, once")
    shot(tag .. "-gone")
  end

  if phase == "after" then
    for _ = 1, 900 do if game.phase == "field" or (game.phase == "boot" and game.boot) then break end L.wait(1) end
    game:_handleBootAction({ action = "continue" })
    for i = 1, 4000 do
      if game.phase == "field" then break end
      if game.phase == "quest_log" and i % 30 == 0 then L.tap("b") end
      L.wait(1)
    end
    L.wait(60)
    if not L.check(game.phase == "field" and game.session ~= nil, "CONTINUE reached the field") then return L.finish() end
    ctx = L.tbd().ctx
    C = ctx.C
    L.check(L.session().map == "FR_WHIRL_ISLANDS_B2F" and ctx.var("VAR_MAP_SCENE_WHIRL_ISLANDS_B2F") == 1, "CONTINUE: " .. L.where())
    shot("continue")
    L.step("left")
    L.check(not L.event() and present("OBJ_EVENT_GFX_SABRINA") == nil, "no SABRINA again")
    return L.finish()
  end

  if not L.startScenario("whirlislands") then return L.finish() end
  ctx = L.tbd().ctx
  C = ctx.C
  L.note("start " .. L.where())

  ---------------------------------------------------------------- to the islands
  L.check(travel(27, 44) == "there", "walked to the shore: " .. L.where())
  talk("right")
  has(surfed("surf"), "SURF")
  L.check(Player.surfing, "surfing off Cianwood")
  for _ = 1, 12 do
    if L.session().map == "FR_ROUTE_41" then break end
    L.step("right")
  end
  L.check(L.session().map == "FR_ROUTE_41", "onto Route 41: " .. L.where())
  shot("route41")
  local function atWhirlpool()
    L.check(travel(22, 11) == "there", "above the whirlpool: " .. L.where())
    L.face("down")
  end
  atWhirlpool()
  shot("whirlpool")
  L.step("down")
  L.check(L.where() == "FR_ROUTE_41 22,11", "the whirlpool cannot be crossed: " .. L.where())
  ctx.setFlag("FLAG_JOHTO_BADGE07_GET", false)
  talk("down")
  local no = scene("whirlpool-no-badge")
  has(no, "It's a vicious WHIRLPOOL!")
  has(no, "A POKéMON may be able to pass it.")
  ctx.setFlag("FLAG_JOHTO_BADGE07_GET")
  talk("down")
  local said = scene("whirlpool-no", "b")
  has(said, "Want to use WHIRLPOOL?")
  L.check(Collision.behavior(22, 12) == 0x14, "NO leaves it as it is")
  talk("down")
  L.through(function() return not (Message.isOpen() or Choice.isOpen()) end, "a", 2000, true)
  for i = 1, 4 do L.wait(14) shot("whirlpool-move-" .. i) end
  has(said .. scene("whirlpool-yes"), "used WHIRLPOOL")
  L.check(Collision.behavior(22, 12) ~= 0x14, "the whirlpool is calm: behavior " .. tostring(Collision.behavior(22, 12)))
  shot("whirlpool-calm")
  L.step("down")
  L.step("down")
  L.check(L.where() == "FR_ROUTE_41 22,13", "across it: " .. L.where())
  -- it is back after the map is left
  warpTo("FR_CIANWOOD_CITY", 23, 44)
  warpTo("FR_ROUTE_41", 22, 11)
  L.check(Collision.behavior(22, 12) == 0x14, "the whirlpool is back after leaving the route")
  -- (surfing again after that reload is by walking the same way from Cianwood)
  warpTo("FR_CIANWOOD_CITY", 27, 44)
  talk("right")
  surfed("surf-again")
  for _ = 1, 12 do
    if L.session().map == "FR_ROUTE_41" then break end
    L.step("right")
  end
  atWhirlpool()
  talk("down")
  scene("whirlpool-again")
  -- ashore below the north-west island's door and in
  if L.check(voyage(12, 18) == "there", "across the islets to the north-west island's door: " .. L.where()) then
    shot("island-door")
    L.step("up")
    L.wait(60)
  end
  L.check(L.session().map == "FR_WHIRL_ISLANDS_NW", "into the Whirl Islands: " .. L.where())
  shot("nw-cave")

  -- The caves to B2F are plain maze (ladders, ledges and water): warp to B2F's
  -- entrance from the south-west cave.
  ---------------------------------------------------------------- SABRINA
  local function toLanding()
    warpTo("FR_WHIRL_ISLANDS_B2F", 13, 31, "left")
    L.check(travel(10, 31) == "there", "off the ladder's rock: " .. L.where())
    talk("left")
    surfed("surf-b2f")
    L.check(Player.surfing, "surfing on B2F")
  end
  toLanding()
  shot("b2f")
  -- 1) ashore on the landing: getting off the water is not a step taken (the C: a
  -- held jump under locked controls), so the scene begins on the next step
  L.check(travel(8, 28) == "there", "up the water: " .. L.where())
  L.step("up")
  L.wait(30)
  L.check(L.where() == "FR_WHIRL_ISLANDS_B2F 8,27" and not Player.surfing and not L.event(), "ashore, nothing yet: " .. L.where())
  shot("ashore")
  L.step("up")
  sabrina("first", "8,26", "7,26", "left", "right")
  L.step("down")
  L.check(not L.event(), "no second scene")
  L.step("up")
  -- leave and come back
  warpTo("FR_WHIRL_ISLANDS_SW", 17, 15)
  toLanding()
  L.check(travel(8, 27) == "there" and not L.event() and present("OBJ_EVENT_GFX_SABRINA") == nil, "back again: no SABRINA: " .. L.where())
  -- 2) and 3) the other shapes of the meeting, on the landing's top row
  local function again(tag, fromX, fromY, direction, where, herAt, facing, herFacing)
    warpTo("FR_WHIRL_ISLANDS_B2F", fromX, fromY, direction)
    ctx.setVar("VAR_MAP_SCENE_WHIRL_ISLANDS_B2F", 0)
    L.step(direction)
    sabrina(tag, where, herAt, facing, herFacing)
  end
  again("beside", 6, 27, "up", "6,26", "7,26", "right", "left")
  again("in-front", 8, 27, "left", "7,27", "7,26", "up", "down")
  L.check(game:saveGame() ~= false, "saved")
  L.finish()
end
