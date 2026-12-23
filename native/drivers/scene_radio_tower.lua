-- scene: radio-tower
-- phases: broadcast tower after
-- Starts: broadcast = `scenario mahoganygym` (Pryce is reached by warp over his
-- ice floor and beaten with a shortened battle; the exit to town is walked);
-- tower = `scenario radiotower` (Goldenrod, the Radio Tower, the Underground,
-- the warehouse, the Radio Tower again, all on foot); after = CONTINUE.
-- Not covered: losing any of the battles; Silver at (19,5); the ordinary
-- trainers' own lines; the Underground's shops and hair cuts.
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_radio_tower-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Map = require("src.core.game3.map")
  local Collision = require("src.core.game3.collision")
  local Battle = require("src.core.game3.battle")
  local Pokemon = require("src.core.game3.pokemon")
  local Audio = require("src.core.game3.audio")
  local Bag = require("src.core.game3.bag")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local ctx, C

  local shotN = 0
  os.execute(('rm -rf "%s/%s" && mkdir -p "%s/%s"'):format(os.getenv("POKEPORT_SHOT_DIR"), phase, os.getenv("POKEPORT_SHOT_DIR"), phase))
  local function shot(name)
    shotN = shotN + 1
    L.shot(("%s/%03d-%s.png"):format(phase, shotN, name))
  end
  local function fight(onStart)
    local first = true
    while L.toCommand() do
      if first and onStart then onStart() end
      first = false
      L.foeToOneHp()
      L.healPlayer()
      local mon, slot = L.battle().player.mon, 1
      for i, id in ipairs(mon.moves) do
        if (Pokemon.battleMove(id).power or 0) > 1 and (mon.pp[i] or 0) > 0 then slot = i break end
      end
      L.useMove(slot)
    end
  end
  -- Through text and battles until the game waits for the player (and done()
  -- holds); a picture of every page and of every battle's first menu. Returns
  -- what was said.
  local function scene(label, answer, done)
    local n, calm = 0, 0
    for _ = 1, 30000 do
      if Battle.isActive() then
        fight(function() n = n + 1 if label then shot(label .. "-battle" .. n) end end)
        calm = 0
      elseif Message.isOpen() or Choice.isOpen() then
        L.throughPages(function() return Battle.isActive() or not (Message.isOpen() or Choice.isOpen()) end, answer or "a",
          function() n = n + 1 if label then shot(label .. "-" .. n) end end, 5000, true)
        calm = 0
      elseif L.event() or L.busy() then
        L.wait(1)
        calm = 0
      else
        L.wait(1)
        calm = calm + 1
        if calm >= 20 and (not done or done()) then break end
        if calm > 900 then L.check(false, (label or "scene") .. " came to its end") break end
      end
    end
    local text = (table.concat(L.lines(), " | "):gsub("\n", " "))
    if label then L.note(label .. ": " .. text) end
    return text
  end
  local function has(text, needle) return L.check(text:find(needle, 1, true) ~= nil, "said: " .. needle) end
  local function inOrder(text, needles)
    local from = 1
    for _, needle in ipairs(needles) do
      local at = text:find(needle, from, true)
      L.check(at ~= nil, "said, in order: " .. needle)
      if at then from = at + #needle end
    end
  end
  local function travel(x, y)
    local blocked = 0
    for _ = 1, 30 do
      local how = L.goTo(x, y, blocked < 6)
      if how == "there" or how == "map" then return how end
      if how == nil then
        blocked = blocked + 1 -- somebody who wanders may be standing in the way
        if blocked > 6 then return nil end
        L.wait(90)
      else
      L.note("on the way to " .. x .. "," .. y .. ": an event at " .. L.where())
      L.note("  said: " .. scene(nil):sub(1, 200))
      end
    end
  end
  local function talk(direction, mayWalkOff)
    L.face(direction)
    for _ = 1, 4 do
      L.wait(8)
      L.tap("a")
      L.wait(12)
      if L.event() then return true end
    end
    if mayWalkOff then return false end
    L.check(false, "somebody or something answered " .. direction .. " of " .. L.where())
  end
  -- Talk to the object with this graphics name, from whichever side can be reached.
  local function talkTo(gfx, x, y)
    local who, best
    for _, o in pairs(Objects._byId) do
      if o.graphicsId == C.event_objects[gfx] and not o.hidden and not o.invisible and o.visible ~= false then
        local d = x and math.abs(o.cellX - x) + math.abs(o.cellY - y) or 0
        if not best or d < best then who, best = o, d end
      end
    end
    if not L.check(who ~= nil, gfx .. " is here") then return false end
    for _ = 1, 6 do
      for _, side in ipairs({ { 0, 1, "up" }, { 1, 0, "left" }, { -1, 0, "right" }, { 0, -1, "down" } }) do
        local sx, sy = who.cellX + side[1], who.cellY + side[2]
        if Collision.isWalkable(sx, sy) and ((Player.cellX == sx and Player.cellY == sy) or L.goTo(sx, sy, true) == "there")
          and who.cellX + side[1] == Player.cellX and who.cellY + side[2] == Player.cellY then
          if talk(side[3], true) then return true end -- else: they wandered off; go after them
        end
        if L.event() then scene(nil) end
      end
    end
    return L.check(false, "reached " .. gfx)
  end
  local function present(gfx)
    for _, o in pairs(Objects._byId) do
      if o.graphicsId == C.event_objects[gfx] and not o.hidden and not o.invisible and o.visible ~= false then return o end
    end
  end
  local function warpTo(map, x, y, facing)
    Map.load(nil, game, map, { x = x, y = y, facing = facing or "up" })
    L.wait(50)
  end
  local function count(item) return Bag.get(L.session().bag, ctx.item(item)) or 0 end
  local function song() return tonumber(Audio.currentMapMusic()) or -1 end
  -- Onto a stair or arrow warp at x,y (stairs are entered from below), then
  -- press toward it.
  local function stairs(x, y, direction, expect)
    local from = L.session().map
    if travel(x, y) ~= "map" then
      for _ = 1, 4 do
        if L.session().map ~= from then break end
        L.step(direction)
        L.wait(20)
        if L.event() then scene(nil) end
      end
    end
    L.wait(40)
    return L.check(L.session().map == expect, "to " .. expect .. ": " .. L.where())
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
  else
    if not L.startScenario(phase == "broadcast" and "mahoganygym" or "radiotower") then return L.finish() end
  end
  ctx = L.tbd().ctx
  C = ctx.C
  L.note("start " .. L.where())

  ------------------------------------------------------------------ the broadcast
  if phase == "broadcast" then
    L.step("up")
    L.wait(40)
    L.check(L.session().map == "FR_MAHOGANY_GYM", "into the Gym: " .. L.where())
    warpTo("FR_MAHOGANY_GYM", 6, 4)
    talk("up")
    scene("pryce")
    L.check(ctx.flag("FLAG_JOHTO_BADGE07_GET") and ctx.var("VAR_MAP_SCENE_MAHOGANY_TOWN") == 1, "Pryce beaten, the broadcast armed")
    L.check(not ctx.flag("FLAG_RADIO_TOWER_TAKEOVER"), "no takeover yet inside the Gym")
    warpTo("FR_MAHOGANY_GYM", 5, 16, "down")
    L.step("down")
    L.wait(20)
    if L.session().map == "FR_MAHOGANY_GYM" then L.step("down") end
    L.wait(30)
    L.check(L.session().map == "FR_MAHOGANY_TOWN", "out of the Gym: " .. L.where())
    local said = scene("broadcast")
    inOrder(said, { "...Crackle... Bzzt...", "Every radio in MAHOGANY TOWN", "This is TEAM ROCKET! We have taken",
      "over the RADIO TOWER in GOLDENROD" })
    L.check(ctx.flag("FLAG_RADIO_TOWER_TAKEOVER") and ctx.var("VAR_MAP_SCENE_MAHOGANY_TOWN") == 2, "the takeover has started")
    L.check(present("OBJ_EVENT_GFX_GENTLEMAN") ~= nil, "a man stands on the east road")
    shot("after-broadcast")
    if talkTo("OBJ_EVENT_GFX_GENTLEMAN") then shot("road-blocker-talk") scene("road-blocker") end
    -- leave and come back: no second broadcast
    warpTo("FR_MAHOGANY_TOWN_MART", 4, 6)
    warpTo("FR_MAHOGANY_TOWN", 6, 14, "down")
    L.wait(60)
    L.check(not L.event() and present("OBJ_EVENT_GFX_GENTLEMAN") ~= nil, "back again: no second broadcast, the man still there")
    return L.finish()
  end

  ------------------------------------------------------------------ the takeover
  if phase == "tower" then
    L.check(ctx.flag("FLAG_RADIO_TOWER_TAKEOVER") and not ctx.flag("FLAG_CLEARED_RADIO_TOWER"), "the Rockets hold the tower")
    shot("goldenrod")
    talkTo("OBJ_EVENT_GFX_ROCKET_M", 6, 16)
    has(scene("goldenrod-rocket"), "TEAM ROCKET's running the show now!")
    travel(5, 16)
    L.step("up")
    L.wait(60)
    L.check(L.session().map == "FR_RADIO_TOWER_1F", "into the Radio Tower: " .. L.where())
    L.check(song() == C.songs.MUS_ROCKET_HIDEOUT, "the tower plays Team Rocket's theme: " .. song())
    shot("1f")
    travel(3, 8)
    talk("right")
    has(scene("receptionist"), "we're not offering any tours today")
    stairs(15, 2, "right", "FR_RADIO_TOWER_2F")
    shot("2f")
    stairs(2, 2, "left", "FR_RADIO_TOWER_3F")
    shot("3f")
    -- the shutter and its slot, without the KEYCARD
    travel(14, 7)
    talk("up")
    has(scene("slot-without-card"), "It's the KEYCARD slot.")
    L.check(not ctx.flag("FLAG_USED_KEYCARD") and not Collision.isWalkable(16, 6), "the shutter stays shut")
    stairs(9, 2, "right", "FR_RADIO_TOWER_4F")
    shot("4f")
    stairs(2, 2, "left", "FR_RADIO_TOWER_5F")
    shot("5f")
    L.check(present("OBJ_EVENT_GFX_GENTLEMAN") ~= nil, "the 'DIRECTOR' is in his office")
    L.step("down")
    local james = scene("james", "a", function() return ctx.var("VAR_MAP_SCENE_RADIO_TOWER_5F") == 1 end)
    inOrder(james, { "Y-you! You came to rescue me?", "Is that what you were expecting?", "Remember me from the HIDEOUT in",
      "the real DIRECTOR? Sure, I'll tell", "OK, OK. I'll tell you where he is.", "We stashed the real DIRECTOR in the",
      "BASEMENT KEY" })
    L.check(count("BASEMENT_KEY") == 1, "the BASEMENT KEY is in the bag")
    shot("james-after")
    -- down and out
    stairs(2, 2, "left", "FR_RADIO_TOWER_4F")
    stairs(7, 2, "right", "FR_RADIO_TOWER_3F")
    stairs(2, 2, "left", "FR_RADIO_TOWER_2F")
    stairs(15, 2, "right", "FR_RADIO_TOWER_1F")
    travel(2, 9)
    L.step("down")
    L.wait(60)
    L.check(L.session().map == "FR_GOLDENROD_CITY", "out of the tower: " .. L.where())
    ---------------------------------------------------------- the Underground
    travel(10, 8)
    L.step("up")
    L.wait(60)
    L.check(L.session().map == "FR_GOLDENROD_CITY_UNDERGROUND_NORTH_ENTRANCE", "into the north entrance: " .. L.where())
    stairs(7, 4, "left", "FR_GOLDENROD_UNDERGROUND")
    shot("underground")
    travel(13, 9)
    talk("up")
    local door = scene("basement-door")
    has(door, "The BASEMENT KEY opened the door.")
    L.check(ctx.flag("FLAG_USED_BASEMENT_KEY"), "the basement door is open")
    shot("basement-open")
    L.step("up")
    L.wait(60)
    L.check(L.session().map == "FR_GOLDENROD_UNDERGROUND_SWITCH_ROOMS", "down to the switch rooms: " .. L.where())
    shot("switch-rooms")
    local function walkable(n)
      local at = { { 16, 6 }, { 10, 6 }, { 2, 6 }, { 2, 10 }, { 10, 10 }, { 16, 10 }, { 12, 8 }, { 6, 8 }, { 12, 12 }, { 6, 12 }, { 18, 12 } }
      return Collision.isWalkable(at[n][1], at[n][2])
    end
    local function openShutters()
      local out = {}
      for n = 1, 11 do if walkable(n) then out[#out + 1] = n end end
      return table.concat(out, ",")
    end
    L.check(openShutters() == "", "all eleven shutters start shut: " .. openShutters())
    -- Silver
    L.goTo(19, 4, true)
    local silver = scene("silver", "a", function() return ctx.var("VAR_MAP_SCENE_GOLDENROD_UNDERGROUND_SWITCH_ROOMS") == 1 end)
    inOrder(silver, { "Hold it!", "I saw you, so I tailed you.", "That was just a fluke.", "Why do I lose?", "Is what that LANCE guy said true?",
      "I won't give up my dream of" })
    L.check(present("OBJ_EVENT_GFX_SILVER") == nil, "Silver has left")
    shot("silver-after")
    local function flip(x, name, answer, expect)
      travel(x, 2)
      talk("up")
      local text = scene("switch-" .. name, answer)
      shot("switch-" .. name .. "-after")
      L.check(openShutters() == expect, ("after %s the open shutters are %s (want %s)"):format(name, openShutters(), expect))
      return text
    end
    local no = flip(2, "3-no", "b", "")
    has(no, "It's labeled SWITCH 3.")
    has(no, "It's OFF. Turn it ON?")
    flip(2, "3", "a", "3,7,10")
    flip(10, "2", "a", "3,5,7,10")
    flip(16, "1", "a", "3,5,6,8,9,11")
    L.check(ctx.var("VAR_UNDERGROUND_SWITCHES") == 7 and ctx.var("VAR_UNDERGROUND_DOORS") == 1460,
      "the variables: " .. ctx.var("VAR_UNDERGROUND_SWITCHES") .. " " .. ctx.var("VAR_UNDERGROUND_DOORS"))
    -- OFF again for one, and back on: order matters
    local off = flip(2, "3-off", "a", "3,5,6,7,10")
    has(off, "It's ON. Turn it OFF?")
    -- the emergency switch is beyond the shutters; then back to the answer
    flip(2, "3-again", "a", "3,5,6,8,9,11")
    flip(2, "3-off2", "a", "3,5,6,7,10")
    ---------------------------------------------------------- reset by leaving and coming back
    stairs(23, 3, "up", "FR_GOLDENROD_UNDERGROUND")
    L.step("down")
    L.step("up")
    L.wait(60)
    L.check(L.session().map == "FR_GOLDENROD_UNDERGROUND_SWITCH_ROOMS", "back in the switch rooms: " .. L.where())
    L.check(openShutters() == "3,5,6,7,10", "the shutters are as they were left: " .. openShutters())
    L.check(present("OBJ_EVENT_GFX_SILVER") == nil, "Silver does not come again")
    travel(19, 4)
    L.check(not L.event(), "no second scene with Silver")
    -- the known way: all off, then 3, 2, 1
    local function setSwitch(x, on)
      travel(x, 2)
      talk("up")
      scene(nil, on and "a" or "a")
    end
    local bits = ctx.var("VAR_UNDERGROUND_SWITCHES")
    for i, x in ipairs({ 16, 10, 2 }) do
      if bit.band(bits, bit.lshift(1, i - 1)) ~= 0 then setSwitch(x, false) end
    end
    L.check(ctx.var("VAR_UNDERGROUND_SWITCHES") == 0 and openShutters() == "", "every switch off shuts everything: " .. openShutters())
    setSwitch(2) setSwitch(10) setSwitch(16)
    L.check(openShutters() == "3,5,6,8,9,11", "3, 2, 1 again: " .. openShutters())
    shot("shutters-open")
    -- the emergency switch, down by the stairs to the warehouse: a fixed set, then everything shuts
    if L.check(travel(20, 12) == "there", "reached the emergency switch: " .. L.where()) then
      talk("up")
      has(scene("emergency-on", "a"), "It's labeled EMERGENCY.")
      shot("emergency-on-after")
      L.check(ctx.var("VAR_UNDERGROUND_SWITCHES") == 15 and openShutters() == "3,5,6,8,9,11", "emergency on: " .. openShutters())
      talk("up")
      has(scene("emergency-off", "a"), "It's ON. Turn it OFF?")
      L.check(ctx.var("VAR_UNDERGROUND_SWITCHES") == 0 and openShutters() == "", "emergency off shuts everything: " .. openShutters())
      talk("up")
      scene("emergency-again", "a")
      L.check(openShutters() == "3,5,6,8,9,11", "and on again: " .. openShutters())
    end
    stairs(22, 10, "down", "FR_GOLDENROD_UNDERGROUND_WAREHOUSE")
    shot("warehouse")
    talkTo("OBJ_EVENT_GFX_GENTLEMAN")
    local director = scene("director")
    inOrder(director, { "DIRECTOR: Who? What? You came to", "Taken over by TEAM ROCKET?", "Here. Take this KEYCARD.", "KEYCARD",
      "Use that to open the", "I'm begging you to help." })
    L.check(count("KEYCARD") == 1 and ctx.flag("FLAG_RESCUED_RADIO_DIRECTOR"), "the KEYCARD is in the bag")
    talkTo("OBJ_EVENT_GFX_GENTLEMAN")
    local again = scene("director-again")
    L.check(again:find("Please save the RADIO TOWER", 1, true) and not again:find("Take this KEYCARD", 1, true), "he does not give it twice")
    -- The back way out, through the Department Store's basement lift.
    stairs(17, 2, "up", "FR_GOLDENROD_CITY_DEPARTMENT_STORE_1F")
    shot("department-store")
    travel(2, 14)
    L.step("down")
    L.wait(60)
    L.check(L.session().map == "FR_GOLDENROD_CITY", "out into Goldenrod: " .. L.where())
    ---------------------------------------------------------- the tower again
    travel(5, 16)
    L.step("up")
    L.wait(60)
    stairs(15, 2, "right", "FR_RADIO_TOWER_2F")
    stairs(2, 2, "left", "FR_RADIO_TOWER_3F")
    travel(14, 7)
    talk("up")
    has(scene("slot-with-card"), "LOUIE inserted the KEYCARD.")
    L.check(ctx.flag("FLAG_USED_KEYCARD") and Collision.isWalkable(16, 6), "the shutter is open")
    shot("3f-shutter-open")
    stairs(15, 2, "right", "FR_RADIO_TOWER_4F")
    stairs(15, 2, "right", "FR_RADIO_TOWER_5F")
    shot("5f-east")
    L.check(present("OBJ_EVENT_GFX_EXECUTIVE_MAX") ~= nil, "Max is at the studio desk")
    local shots = {}
    talkTo("OBJ_EVENT_GFX_ROCKET_F", 17, 3)
    inOrder(scene("jessie"), { "Remember me from the HIDEOUT in", "I lost then, but I won't this time.", "I fought hard, but I still lost" })
    travel(17, 6)
    L.step("down")
    for i = 1, 20000 do
      if Battle.isActive() then break end
      if Message.isOpen() and not Message.isTyping() then
        local page = tostring(Message.currentPage() or "")
        if not shots[page] then shots[page] = true L.wait(2) shot("boss-before") end
        L.tap("a")
        L.wait(10)
      else
        L.wait(1)
      end
    end
    local where = {}
    local function at(gfx) local o = present(gfx) return o and (o.cellX .. "," .. o.cellY .. " " .. o.facing) or "gone" end
    L.lines()
    fight(function() shot("boss-battle") end)
    local fought = (table.concat(L.lines(), " | "):gsub("\n", " "))
    has(fought, "No! Forgive me, GIOVANNI!")
    local said, taps, moves = {}, nil, {}
    local last, n = nil, 0
    for i = 1, 20000 do
      if ctx.var("VAR_MAP_SCENE_RADIO_TOWER_5F") == 2 and not L.event() and not L.busy() then break end
      if Message.isOpen() and not Message.isTyping() then
        local page = tostring(Message.currentPage() or "")
        if page ~= last then
          last = page
          said[#said + 1] = (page:gsub("\n", " "))
          L.wait(2)
          n = n + 1
          shot("max-" .. n)
          if page:find("Sorry won't cut it", 1, true) then
            where.max, where.me = at("OBJ_EVENT_GFX_EXECUTIVE_MAX"), L.where() .. " " .. Player.facing
          elseif page:find("thank you!", 1, true) then
            where.director, where.me2 = at("OBJ_EVENT_GFX_GENTLEMAN"), L.where() .. " " .. Player.facing
            where.gone = at("OBJ_EVENT_GFX_EXECUTIVE_MAX") .. " / " .. at("OBJ_EVENT_GFX_ROCKET_F") .. " / " .. at("OBJ_EVENT_GFX_ROCKET_M")
          end
        end
        L.tap("a")
        L.wait(10)
      elseif Battle.isActive() then
        L.check(false, "no second battle")
        break
      else
        if i % 20 == 0 and #moves < 30 and (Space.vm and Space.vm:isRunning()) then moves[#moves + 1] = true shot("max-move") end
        L.wait(1)
      end
    end
    local all = table.concat(said, " | ")
    L.note("boss: " .. all)
    inOrder(all, { "How could this be?", "MAX... I'm sorry.", "MAX: Sorry won't cut it.", "the best POK", "JOHTO strays.",
      "Well, CHAMPION.", "The broadcast did its job.", "getting stronger every day", "TEAM ROCKET, pull out!",
      "thank you!", "There used to be a tower", "TIN TOWER", "take this, too", "It shines like silver", "OK, I better go to my OFFICE." })
    L.note(("max %s, player %s; director %s, player %s; then %s"):format(tostring(where.max), tostring(where.me),
      tostring(where.director), tostring(where.me2), tostring(where.gone)))
    L.check(where.max == "15,9 up" and where.me == "FR_RADIO_TOWER_5F 15,7 down", "Max walked up to the player, who looks down at him")
    L.check(where.director == "16,7 left" and where.me2 == "FR_RADIO_TOWER_5F 15,7 right", "the DIRECTOR came round to the player")
    L.check(where.gone == "gone / gone / gone", "Max and the Rockets have gone: " .. tostring(where.gone))
    L.check(ctx.flag("FLAG_CLEARED_RADIO_TOWER") and count("CLEAR_BELL") == 1 and count("SILVER_WING") == 1,
      "the tower cleared, the CLEAR BELL and SILVER WING received")
    shot("after-director")
    L.check(present("OBJ_EVENT_GFX_GENTLEMAN") == nil, "the DIRECTOR went back to his office")
    ---------------------------------------------------------- the tower back to normal
    stairs(10, 2, "left", "FR_RADIO_TOWER_4F")
    L.check(present("OBJ_EVENT_GFX_ROCKET_M") == nil and present("OBJ_EVENT_GFX_ROCKET_F") == nil, "no Rockets on 4F")
    talkTo("OBJ_EVENT_GFX_WOMAN_2")
    has(scene("mary-after"), "OAK'S POK")
    stairs(14, 2, "left", "FR_RADIO_TOWER_3F")
    talkTo("OBJ_EVENT_GFX_COOLTRAINER_F")
    local tm = scene("tm11")
    has(tm, "You're my hero!")
    has(tm, "It's SUNNY DAY.")
    L.check(count("TM11") == 1, "TM11 SUNNY DAY")
    stairs(2, 2, "left", "FR_RADIO_TOWER_2F")
    stairs(15, 2, "right", "FR_RADIO_TOWER_1F")
    L.check(song() ~= C.songs.MUS_ROCKET_HIDEOUT, "the tower plays its own music again: " .. song())
    travel(3, 8)
    talk("right")
    has(scene("receptionist-after"), "Welcome!")
    travel(2, 9)
    L.step("down")
    L.wait(60)
    L.check(L.session().map == "FR_GOLDENROD_CITY", "out: " .. L.where())
    shot("goldenrod-after")
    L.check(present("OBJ_EVENT_GFX_ROCKET_M") == nil, "no Rocket in Goldenrod")
    L.check(game:saveGame() ~= false, "saved")
    return L.finish()
  end

  ------------------------------------------------------------------ after: CONTINUE
  L.check(L.session().map == "FR_GOLDENROD_CITY" and ctx.flag("FLAG_CLEARED_RADIO_TOWER") and count("CLEAR_BELL") == 1
    and count("SILVER_WING") == 1 and count("TM11") == 1, "CONTINUE: in Goldenrod, the tower cleared, the gifts kept")
  L.check(present("OBJ_EVENT_GFX_ROCKET_M") == nil, "still no Rocket in the city")
  shot("continue")
  warpTo("FR_RADIO_TOWER_5F", 3, 8, "up")
  L.check(present("OBJ_EVENT_GFX_GENTLEMAN") ~= nil and present("OBJ_EVENT_GFX_EXECUTIVE_MAX") == nil
    and present("OBJ_EVENT_GFX_ROCKER") ~= nil, "5F: the real DIRECTOR and BEN, no Max")
  shot("5f-after")
  if talkTo("OBJ_EVENT_GFX_GENTLEMAN") then has(scene("director-office"), "DIRECTOR: Hello, LOUIE!") end
  warpTo("FR_RADIO_TOWER_5F", 17, 6, "down") -- the east corridor is reached from the other stairs
  L.step("down")
  L.wait(30)
  L.check(L.where() == "FR_RADIO_TOWER_5F 17,7" and not L.event(), "no boss scene again")
  warpTo("FR_RADIO_TOWER_3F", 14, 8)
  L.check(Collision.isWalkable(16, 6), "3F: the shutter stays open")
  shot("3f-after")
  warpTo("FR_GOLDENROD_UNDERGROUND", 10, 10)
  L.check(Collision.isWalkable(13, 8), "the basement door stays open")
  warpTo("FR_GOLDENROD_UNDERGROUND_SWITCH_ROOMS", 22, 5)
  L.check(Collision.isWalkable(2, 6) and not Collision.isWalkable(16, 6) and ctx.var("VAR_UNDERGROUND_DOORS") == 1460,
    "the switch rooms' shutters as left")
  shot("switch-rooms-after")
  warpTo("FR_GOLDENROD_UNDERGROUND_WAREHOUSE", 12, 9)
  L.check(present("OBJ_EVENT_GFX_GENTLEMAN") == nil and present("OBJ_EVENT_GFX_ROCKET_M") == nil, "the warehouse is empty")
  shot("warehouse-after")
  L.finish()
end
