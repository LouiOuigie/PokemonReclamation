-- scene: lake-hideout
-- Starts: lake = `scenario route42` (Route 43's toll gate and the Lake are entered
-- by warp onto their maps, then walked); hideout = `scenario mahogany`; after = CONTINUE
-- from the hideout phase's save (gate, Lake and hideout floors reached by warp).
-- Not covered: losing the Gyarados/executive battles; the walking between floors
-- beyond what the phases do; trainers' own lines outside the story ones.
-- phases: lake hideout after
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_lake_hideout-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Map = require("src.core.game3.map")
  local Collision = require("src.core.game3.collision")
  local Battle = require("src.core.game3.battle")
  local Pokemon = require("src.core.game3.pokemon")
  local ShowMon = require("src.core.game3.field_move_show_mon")
  local Audio = require("src.core.game3.audio")
  local Bag = require("src.core.game3.bag")
  local ctx

  -- Pictures: .tbd/native/scene_lake_hideout/PHASE/NNN-name.png
  local shotN = 0
  os.execute(('rm -rf "%s/%s" && mkdir -p "%s/%s"'):format(os.getenv("POKEPORT_SHOT_DIR"), phase, os.getenv("POKEPORT_SHOT_DIR"), phase))
  local function shot(name)
    shotN = shotN + 1
    L.shot(("%s/%03d-%s.png"):format(phase, shotN, name))
  end
  local function dump(label)
    local def = Collision._mapDef
    local w, h = def.midLayout.width, def.midLayout.height
    print(("MAP %s %s %dx%d player %d,%d"):format(label or "", tostring(L.session().map), w, h, Player.cellX, Player.cellY))
    for y = 0, h - 1 do
      local row = {}
      for x = 0, w - 1 do
        local ch
        if x == Player.cellX and y == Player.cellY then ch = "@"
        elseif Objects.at(x, y) then ch = "o"
        elseif Collision._warps[y * 1024 + x] then ch = "W"
        elseif Collision.isWater(x, y) then ch = "~"
        elseif Collision.isWalkable(x, y) then ch = "."
        else ch = "#" end
        row[#row + 1] = ch
      end
      print(("MAP %2d %s"):format(y, table.concat(row)))
    end
  end
  local function said() return (table.concat(L.lines(), " | "):gsub("\n", " ")) end
  -- Win the battle that is starting or going on: every foe to 1 HP, a damaging move.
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
  local resolve
  -- Walk to x,y; trainers and traps on the way are fought.
  local function travel(x, y)
    for _ = 1, 30 do
      local how = L.goTo(x, y)
      if how == "there" or how == "map" then return how end
      if how == nil then return nil end
      L.note("on the way to " .. x .. "," .. y .. ": an event at " .. L.where())
      L.note("  said: " .. resolve():sub(1, 300))
    end
  end
  -- A scene: through text and battles until the game waits for the player (and
  -- done() holds); a picture of every page of text and of every battle's first menu.
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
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
        if calm > 600 then L.check(false, (label or "scene") .. " came to its end") break end
      end
    end
    local text = said()
    if label then L.note(label .. ": " .. text) end
    return text
  end
  resolve = function() return scene(nil) end
  local function has(text, needle, label)
    return L.check(text:find(needle, 1, true) ~= nil, label or ("said: " .. needle))
  end
  local function warpTo(map, x, y, facing)
    Map.load(nil, game, map, { x = x, y = y, facing = facing or "up" })
    L.wait(50)
  end
  local function count(item) return Bag.get(L.session().bag, ctx.item(item)) or 0 end
  -- BAG, the POKé BALLS pocket, its first ball, USE.
  local BagMenu = require("src.ui.game3.bag_menu")
  local Ui = require("src.core.game3.battle.ui")
  local function throwBall()
    for _ = 1, 4 do
      if Ui._menuIndex == 2 then break end
      L.tap(Ui._menuIndex % 2 == 1 and "right" or "up")
      L.wait(6)
    end
    L.tap("a")
    for _ = 1, 200 do if BagMenu.isOpen() and not L.busy() then break end L.wait(1) end
    L.wait(30)
    for _ = 1, 6 do
      if BagMenu.currentPocket() == "POKE_BALLS" then break end
      L.tap("right")
      L.wait(40)
    end
    L.tap("a")
    L.wait(20)
    L.tap("a")
    L.wait(20)
  end
  local function talk(direction)
    L.face(direction)
    for _ = 1, 4 do -- somebody who looks around may be mid-turn
      L.wait(8)
      L.tap("a")
      L.wait(12)
      if L.event() then return end
    end
  end
  -- Talk to whoever stands nearest to x,y (a trainer who walked up to the player has moved).
  local function talkTo(x, y)
    local who, best
    for _, o in pairs(Objects._byId) do
      local d = math.abs(o.cellX - x) + math.abs(o.cellY - y)
      if not o.hidden and o.visible ~= false and (not best or d < best) then who, best = o, d end
    end
    for _, side in ipairs({ { 0, 1, "up" }, { 1, 0, "left" }, { -1, 0, "right" }, { 0, -1, "down" } }) do
      local sx, sy = who.cellX + side[1], who.cellY + side[2]
      if (Player.cellX == sx and Player.cellY == sy) or L.goTo(sx, sy, true) == "there" then
        return talk(side[3])
      end
    end
    L.check(false, ("reached somebody near %d,%d"):format(x, y))
  end
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  function L.trainerDefeated(id) return Flags.isTrainerDefeated(Space.store, id) end
  local function song() return tonumber(Audio.currentMapMusic()) or -1 end

  local function start(scenario)
    L.tbd().freshGame()
    L.wait(30)
    for _, what in ipairs(L.tbd().scenario(scenario)) do L.note("scenario " .. scenario .. ": not ported: " .. what) end
    L.wait(40)
  end
  if phase == "after" then
    -- CONTINUE plays FireRed's "Previously on..." (the quest log) first; B skips it.
    for _ = 1, 900 do if game.phase == "field" or (game.phase == "boot" and game.boot) then break end L.wait(1) end
    game:_handleBootAction({ action = "continue" })
    local recap = 0
    for i = 1, 4000 do
      if game.phase == "field" then break end
      if game.phase == "quest_log" then
        recap = recap + 1
        if recap == 60 then shot("quest-log") end
        if recap % 30 == 0 then L.tap("b") end
      end
      L.wait(1)
    end
    L.wait(60)
    if not L.check(game.phase == "field" and game.session ~= nil, "CONTINUE reached the field") then return L.finish() end
  elseif not L.boot("new") then return L.finish() end
  ctx = L.tbd().ctx
  local C = ctx.C
  if phase == "after" then
    L.check(L.session().map == "FR_MAHOGANY_GYM" and ctx.flag("FLAG_CLEARED_ROCKET_HIDEOUT") and count("HM09") == 1
      and ctx.var("VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F") == 3, "CONTINUE: in the Gym, the hideout cleared, HM09 kept")
  else
    start(phase == "lake" and "route42" or "mahogany")
  end
  L.note("start " .. L.where())

  ------------------------------------------------------------------ the Lake of Rage
  local function surfToGyarados()
    travel(18, 28)
    talk("up")
    L.through(function() return not L.busy() end, "a")
    for _ = 1, 400 do if Player.surfing and not L.busy() then break end L.wait(1) end
    L.wait(20)
    L.check(Player.surfing, "POLIWRATH surfs from the Lake's south shore")
    for _ = 1, 12 do -- a wild Pokemon may come up on the way
      if Player.cellY == 23 then break end
      L.step("up")
      if L.event() then resolve() end
    end
    L.check(L.where() == "FR_LAKE_OF_RAGE 18,23", "below the RED GYARADOS: " .. L.where())
    local gyarados = Objects.at(18, 22)
    L.check(gyarados ~= nil and gyarados.graphicsId == C.event_objects.OBJ_EVENT_GFX_RED_GYARADOS, "the RED GYARADOS is in the water, with its own sprite")
    shot("gyarados")
    talk("up")
    L.through(function() return Battle.isActive() end, "a", 2000, true)
    L.toCommand()
    local foe = L.battle().enemy.mon
    L.check(foe.species == C.species.SPECIES_GYARADOS and foe.level == 42, "a wild GYARADOS at level 42: " .. tostring(foe.level))
    L.check(Pokemon.isShiny(foe), "it is shiny")
    shot("gyarados-battle")
  end

  if phase == "lake" then
    -- Team Rocket's toll gate on Route 43, entered from the south on foot.
    warpTo("FR_ROUTE_43", 16, 37)
    shot("route43-south-of-gate")
    local money = L.session().money
    L.step("up")
    L.wait(20)
    L.check(L.session().map == "FR_ROUTE_43_GATE", "into the toll gate: " .. L.where())
    local toll = scene("toll")
    has(toll, "Hold it there, kiddo!")
    has(toll, "The toll is ¥1000")
    has(toll, "Thank you very much!")
    L.check(L.session().money == money - 1000, ("the Rockets took ¥1000: %d to %d"):format(money, L.session().money))
    travel(4, 5)
    shot("toll-gate")
    talk("left")
    has(scene("toll-rocket"), "We're making a bundle.")
    travel(4, 2)
    L.step("up")
    L.wait(30)
    L.check(L.session().map == "FR_ROUTE_43", "out of the gate's north door: " .. L.where())
    -- North along Route 43 and onto the Lake's shore (trainers on the way are fought).
    travel(9, 0)
    L.step("up")
    L.wait(30)
    L.check(L.session().map == "FR_LAKE_OF_RAGE", "walked onto the Lake of Rage: " .. L.where())
    shot("lake-arrival")
    L.check(Objects.at(21, 28) == nil, "Lance is not at the Lake before the RED GYARADOS")
    L.check(Objects.at(30, 23) == nil and Objects.at(24, 26) == nil, "the Lake's fishermen are away while the hideout stands")

    -- 1. Knock it out.
    surfToGyarados()
    fight()
    local after = scene("gyarados-beaten")
    has(after, "obtained a RED SCALE")
    L.check(count("RED_SCALE") == 1, "the RED SCALE is in the bag")
    L.check(ctx.flag("FLAG_SAW_RED_GYARADOS") and ctx.flag("FLAG_HIDE_LAKE_OF_RAGE_RED_GYARADOS"), "the RED GYARADOS is gone for good")
    L.check(Objects.at(18, 22) == nil, "nothing is left in the water")
    local lance = Objects.at(21, 28)
    L.check(lance ~= nil and lance.graphicsId == C.event_objects.OBJ_EVENT_GFX_LANCE and lance.facing == "up", "Lance stands on the shore, looking at the Lake")
    shot("gyarados-gone")
    -- Lance: NO first.
    travel(18, 27)
    L.step("down")
    L.check(not Player.surfing, "back on land")
    travel(21, 29)
    shot("lance-before")
    talk("up")
    local no = scene("lance-no", "b")
    has(no, "This lake is full of GYARADOS but nothing else…")
    has(no, "So the MAGIKARP are being forced to evolve…")
    has(no, "LANCE: LOUIE? I didn't expect to find the CHAMPION here.")
    has(no, "I heard TEAM ROCKET took your POKéMON. So that's why you're in")
    has(no, "I saw how you handled that GYARADOS. Your new team is already")
    has(no, "Will you help me")
    has(no, "Oh… Well, if you change your mind, please help me.")
    L.check(ctx.flag("FLAG_REFUSED_TO_HELP_LANCE") and not ctx.flag("FLAG_DECIDED_TO_HELP_LANCE"), "refused: he still waits")
    L.check(Objects.at(21, 28) ~= nil and Objects.at(21, 28).facing == "down", "Lance faces the player")
    -- Leave the map (the fishing guru's house) and come back: he is still there and asks again.
    travel(27, 32)
    L.step("up")
    L.wait(40)
    L.check(L.session().map ~= "FR_LAKE_OF_RAGE", "into the house: " .. L.where())
    L.step("down")
    L.wait(40)
    L.check(L.session().map == "FR_LAKE_OF_RAGE" and Objects.at(21, 28) ~= nil and Objects.at(18, 22) == nil,
      "back outside: Lance waits, the GYARADOS stays gone")
    travel(21, 29)
    talk("up")
    local n = 0
    L.throughPages(function() return ShowMon.isActive() end, "a", function() n = n + 1 shot("lance-yes-" .. n) end, 3000, true)
    for i = 1, 14 do L.wait(18) shot("lance-fly-" .. i) end
    L.through(function() return not L.busy() end, "a")
    local yes = said()
    L.note("lance-yes: " .. yes)
    has(yes, "LANCE: Hm? Are you going to help me?")
    has(yes, "LANCE: Excellent!")
    has(yes, "A mysterious radio broadcast coming from MAHOGANY is the cause.")
    has(yes, "I'll be waiting for you, LOUIE.")
    L.check(ctx.flag("FLAG_DECIDED_TO_HELP_LANCE") and ctx.flag("FLAG_HIDE_LAKE_OF_RAGE_LANCE") and ctx.var("VAR_MAP_SCENE_MAHOGANY_MART") == 1,
      "agreed: Lance has gone to Mahogany's shop")
    L.check(Objects.at(21, 28) == nil, "Lance is gone from the shore")
    shot("lance-gone")
    -- Mahogany's shop: he and DRAGONITE are inside now (the hideout phase plays the scene).

    -- 2. A new game: catch it.
    start("route42")
    warpTo("FR_LAKE_OF_RAGE", 18, 29)
    Bag.add(L.session().bag, ctx.item("ULTRA_BALL"), 80)
    surfToGyarados()
    local party = #L.session().party
    for _ = 1, 60 do
      L.foeToOneHp()
      L.healPlayer()
      throwBall()
      if not L.toCommand() then break end
    end
    local caught = scene("gyarados-caught", "b") -- no nickname
    has(caught, "GYARADOS was caught!", "Gotcha: " .. caught:sub(1, 200))
    has(caught, "obtained a RED SCALE")
    local mine = L.session().party[party + 1]
    if L.check(mine ~= nil and mine.species == C.species.SPECIES_GYARADOS and mine.level == 42, "the GYARADOS is in the party at level 42") then
      L.check(Pokemon.isShiny(mine), "and it is still shiny")
    end
    L.check(ctx.flag("FLAG_SAW_RED_GYARADOS") and Objects.at(18, 22) == nil and Objects.at(21, 28) ~= nil, "caught: gone from the water, Lance on the shore")
    shot("caught-after")
    return L.finish()
  end

  if phase == "hideout" then
    shot("mahogany")
    L.check(Objects.at(6, 14) ~= nil, "the FISHER stands in front of the Gym door")
    L.step("up") -- the souvenir shop's door
    L.wait(30)
    L.check(L.session().map == "FR_MAHOGANY_TOWN_MART", "into the souvenir shop: " .. L.where())
    L.check(song() == C.songs.MUS_ROCKET_HIDEOUT, "the shop plays the hideout's theme: " .. song())
    local mart = scene("mart", "a", function() return ctx.var("VAR_MAP_SCENE_MAHOGANY_MART") == 2 end)
    has(mart, "LANCE: DRAGONITE, HYPER BEAM.")
    has(mart, "What took you, LOUIE?")
    has(mart, "that strange radio signal is coming from here.")
    has(mart, "The stairs are right here.")
    has(mart, "LANCE: LOUIE, we should split up to check this place. I'll go first.")
    L.check(ctx.flag("FLAG_UNCOVERED_MAHOGANY_MART_STAIRS") and ctx.flag("FLAG_HIDE_MAHOGANY_MART_LANCE"), "the stairs are uncovered and Lance has gone down")
    L.check(Objects.at(6, 6) ~= nil, "the BLACK BELT was knocked one step down")
    shot("mart-after")
    travel(6, 7)
    talk("up")
    has(scene("mart-blackbelt"), "Urrgh…")
    travel(7, 1)
    shot("mart-stairs")
    L.step("right")
    L.wait(60)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B1F 27,2", "down the stairs to B1F: " .. L.where())
    L.check(song() == C.songs.MUS_ROCKET_HIDEOUT, "the hideout's theme: " .. song())
    shot("b1f")

    -- B1F: the first camera (24,2): two grunts in turn.
    L.goTo(24, 2, true)
    local camera = scene("camera")
    has(camera, "Hey! Intruder alert!")
    has(camera, "Dang… I failed…")
    has(camera, "It's my turn! There's no escape!")
    has(camera, "Surveillance cams are in the POKéMON statues.")
    L.check(ctx.flag("FLAG_SECURITY_CAMERA_1"), "that camera is spent")
    L.check(Objects.at(19, 2) == nil, "the camera grunt is gone")
    travel(24, 2)
    talk("up")
    has(scene("camera-statue"), "A security camera, made to look like a PERSIAN…")
    -- The secret switch in the computer by the lockers (19,11), through cameras and traps.
    travel(19, 12)
    talk("up")
    has(scene("switch"), "A secret switch! Better press it.")
    L.check(ctx.flag("FLAG_TURNED_OFF_SECURITY_CAMERAS") and ctx.flag("FLAG_SECURITY_CAMERA_5"), "the cameras are off")
    talk("up")
    has(scene("switch-off"), "The switch is turned off.")
    local traps = 0
    for i = 1, 22 do if ctx.flag("FLAG_EXPLODING_TRAP_" .. i) then traps = traps + 1 end end
    L.note("traps sprung on the way: " .. traps)
    travel(3, 14)
    L.wait(60)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B2F 3,14", "the pad to B2F: " .. L.where())
    shot("b2f")
    dump("b2f")
    -- B2F: Lance heals the team.
    L.session().party[1].hp = 5
    L.goTo(5, 14, true)
    local heal = scene("lance-heals")
    has(heal, "LANCE: Are you all right?")
    has(heal, "LANCE: LOUIE, let's give it our best for POKéMON.")
    L.check(L.session().party[1].hp == L.session().party[1].maxHp, "the team is healed")
    L.check(ctx.var("VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F") == 1 and Objects.at(5, 13) == nil, "Lance has walked off")
    -- The transmitter room's door without the password.
    travel(14, 13)
    talk("up")
    has(scene("b2f-door-shut"), "It needs a password to open.")
    L.check(not ctx.flag("FLAG_OPENED_DOOR_TO_ROCKET_HIDEOUT_TRANSMITTER"), "the transmitter room stays shut")
    -- (B2F's corridors between here and the east pad are plain maze: its grunts are fought.)
    travel(26, 14)
    L.step("right")
    L.wait(40)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B3F 27,14", "the pad to B3F: " .. L.where())
    shot("b3f-arrival")
    local pw = scene("passwords")
    has(pw, "LANCE: It takes two passwords to get into the boss's quarters.")
    has(pw, "That ROCKET there very graciously told me so.")
    has(pw, "LOUIE, let's go get the passwords.")
    L.check(ctx.var("VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F") == 1 and Objects.at(26, 14) == nil and Objects.at(25, 14) == nil, "Lance has gone on")
    travel(24, 15)
    talk("up")
    has(scene("b3f-rocket"), "The guy in the cape is incredibly tough…")
    -- The office door without the passwords comes later; first the two grunts who know them.
    -- The office door with one password only is tried below; first the grunts who know them.
    -- (As in FireRed, a trainer says the after-battle line when spoken to again.)
    travel(21, 8)
    talk("up")
    local f5 = scene("grunt-f5")
    has(f5, "Do I know the password?")
    has(f5, "All right. Stop. I'll tell you.")
    L.check(not ctx.flag("FLAG_LEARNED_SLOWPOKETAIL"), "beaten, she has not said it yet")
    talk("up")
    has(scene("grunt-f5-after"), "The password to the boss's room is SLOWPOKETAIL.")
    L.check(ctx.flag("FLAG_LEARNED_SLOWPOKETAIL"), "SLOWPOKETAIL learned")
    travel(8, 15) -- he looks around: he may see the player and walk up
    if not L.trainerDefeated(C.trainers.TRAINER_ROCKET_GRUNTM_28) then
      talkTo(5, 14)
      has(scene("grunt-m28"), "Hyuck-hyuck-hyuck! You're good!")
    end
    talkTo(5, 14)
    has(scene("grunt-m28-after"), "I think it is RATICATE TAIL.")
    L.check(ctx.flag("FLAG_LEARNED_RATICATE_TAIL"), "RATICATE TAIL learned")
    -- Round by B2F to the west room (plain maze): B3F (27,2) -> B2F (27,2) -> B2F (3,2) -> B3F (3,2).
    travel(27, 2)
    L.wait(50)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B2F 27,2", "up to B2F by the north-east pad: " .. L.where())
    travel(3, 2)
    L.wait(50)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B3F 3,2", "down to B3F's west room: " .. L.where())
    -- Silver walks in at (8,10).
    L.goTo(8, 10, true)
    shot("silver-trigger")
    local silver = scene("silver")
    has(silver, "Didn't I tell you that I was going to destroy TEAM ROCKET?")
    has(silver, "who was the guy in the cape who used dragon POKéMON?")
    has(silver, "He told me that I don't love and trust my POKéMON enough.")
    has(silver, "…Humph! I don't have the time for the likes of you!")
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B3F 9,10" and Player.facing == "left", "shoved one step right, still facing him: " .. L.where() .. " " .. Player.facing)
    L.check(ctx.var("VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F") == 2 and ctx.flag("FLAG_HIDE_TEAM_ROCKET_BASE_SILVER"), "Silver has left, without a battle")
    -- The office door: two passwords.
    travel(10, 10)
    talk("up")
    local door = scene("office-door")
    has(door, "LOUIE entered the two passwords.")
    L.check(ctx.flag("FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE"), "the office door is open")
    shot("office-door-open")
    L.step("up")
    L.step("up")
    local boss = scene("executive-m")
    has(boss, "What? Who are you? This is the office of our leader, GIOVANNI.")
    has(boss, "Since TEAM ROCKET disbanded, he has been in training.")
    has(boss, "I won't let anyone disturb this place!")
    has(boss, "GIOVANNI, please forgive me…")
    has(boss, "I have to inform the others…")
    L.check(ctx.var("VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F") == 3 and Objects.at(8, 3) == nil, "the executive has run off")
    shot("office-after")
    travel(7, 3)
    talk("up")
    has(scene("murkrow"), "HAIL GIOVANNI.")
    L.check(ctx.flag("FLAG_LEARNED_HAIL_GIOVANNI"), "HAIL GIOVANNI learned")
    -- Back to B2F's hall (plain maze): B3F (3,2) -> B2F's north corridor -> B3F (27,2) -> B3F (27,14) -> B2F (27,14).
    travel(3, 2)
    L.wait(50)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B2F 3,2", "up to B2F: " .. L.where())
    travel(27, 2)
    L.wait(50)
    travel(27, 14)
    L.wait(50)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B2F 27,14", "B2F's hall again: " .. L.where())
    travel(14, 13)
    talk("up")
    has(scene("b2f-door"), "LOUIE entered the password.")
    L.check(ctx.flag("FLAG_OPENED_DOOR_TO_ROCKET_HIDEOUT_TRANSMITTER"), "the transmitter room is open")
    shot("b2f-door-open")
    L.step("up")
    L.step("up")
    local exec = scene("executive-f", "a", function() return ctx.var("VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F") == 2 end)
    has(exec, "Hold it right there!")
    has(exec, "Sorry, baby. Now get ready to be thrashed.")
    has(exec, "Hey! Don't be so selfish. Spread the fun around.")
    has(exec, "As the interim boss in place of GIOVANNI")
    has(exec, "If you were to join TEAM ROCKET, you could become an EXECUTIVE.")
    has(exec, "We have much bigger plans.")
    has(exec, "LANCE: That did it. We defeated all the ROCKETS here.")
    has(exec, "We have to make all the ELECTRODE faint.")
    has(exec, "LOUIE, let's split the job.")
    L.wait(60)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B2F 11,11", "put beside the transmitter: " .. L.where())
    shot("transmitter")
    dump("b2f-transmitter")
    L.check(Objects.at(25, 13) == nil and Objects.at(21, 14) == nil, "the floor's grunts left with the executive")
    -- Lance's side.
    L.step("right")
    local side = scene("lances-side")
    has(side, "LANCE: Leave this side to me.")
    -- The three ELECTRODE: one caught, two knocked out.
    travel(8, 5)
    shot("electrodes")
    talk("left")
    L.through(function() return Battle.isActive() end, "a", 2000, true)
    L.toCommand()
    local foe = L.battle().enemy.mon
    L.check(foe.species == C.species.SPECIES_ELECTRODE and foe.level == 38, "a wild ELECTRODE at level 38")
    shot("electrode-battle")
    Bag.add(L.session().bag, ctx.item("ULTRA_BALL"), 80)
    local party = #L.session().party
    for _ = 1, 60 do
      L.foeToOneHp()
      L.healPlayer()
      throwBall()
      if not L.toCommand() then break end
    end
    scene("electrode-caught", "b")
    L.check(#L.session().party == party + 1 and L.session().party[party + 1].species == C.species.SPECIES_ELECTRODE, "ELECTRODE caught")
    L.check(ctx.flag("FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_1") and Objects.at(7, 5) == nil and Objects.at(22, 5) == nil, "the first pair of ELECTRODE is gone")
    travel(8, 7)
    talk("left")
    scene("electrode-2")
    L.check(ctx.flag("FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_2") and not ctx.flag("FLAG_CLEARED_ROCKET_HIDEOUT"), "the second is down; the hideout is not cleared yet")
    travel(8, 9)
    talk("left")
    local done = scene("electrode-3", "a", function() return ctx.var("VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F") == 3 end)
    has(done, "LANCE: That odd signal has finally stopped.")
    has(done, "Oh, yes. You should take this.")
    has(done, "HM09")
    has(done, "That's WHIRLPOOL. Teach it to a POKéMON to get across wild water.")
    has(done, "with the BADGE from MAHOGANY GYM.")
    has(done, "TEAM ROCKET took the team you became CHAMPION with")
    has(done, "Your old team is out there. I believe you'll bring them home.")
    has(done, "I look forward to seeing you again!")
    L.check(count("HM09") == 1 and ctx.flag("FLAG_GOT_HM09"), "HM09 is in the bag")
    for _, flag in ipairs({ "FLAG_CLEARED_ROCKET_HIDEOUT", "FLAG_HIDE_ROUTE43_GATE_ROCKETS", "FLAG_HIDE_MAHOGANY_TOWN_FISHER",
      "FLAG_TURNED_OFF_SECURITY_CAMERAS", "FLAG_HIDE_TEAM_ROCKET_BASE_B2F_LANCE" }) do
      L.check(ctx.flag(flag), flag)
    end
    shot("cleared")
    -- The transmitter is off.
    travel(14, 10)
    talk("up")
    has(scene("transmitter-off"), "The radio transmitter has finally stopped its evil broadcast.")
    -- Out the way the player came (plain maze; what traps are left may still go off).
    travel(3, 14)
    L.wait(50)
    L.check(L.where() == "FR_TEAM_ROCKET_BASE_B1F 3,14", "up to B1F: " .. L.where())
    L.check(Objects.at(2, 4) == nil and Objects.at(18, 12) == nil, "B1F's Rockets are gone")
    travel(24, 2)
    L.check(not L.event(), "the camera stays quiet")
    travel(27, 2)
    L.wait(50)
    L.check(L.session().map == "FR_MAHOGANY_TOWN_MART", "up the stairs into the shop: " .. L.where())
    L.check(song() == C.songs.MUS_CHERRYGROVE_CITY, "the shop plays its own tune now: " .. song())
    shot("shop-after")
    travel(4, 3) -- across the counter
    talk("left")
    L.wait(30)
    shot("granny")
    local Shop = require("src.ui.game3.shop_menu")
    L.note("the GRANNY's counter: shop open = " .. tostring(Shop.isOpen and Shop.isOpen()))
    for _ = 1, 12 do if not L.event() and not L.busy() and not (Shop.isOpen and Shop.isOpen()) then break end L.tap("b") L.wait(30) end
    L.lines()
    travel(4, 6)
    L.step("down")
    L.step("down")
    L.wait(40)
    L.check(L.session().map == "FR_MAHOGANY_TOWN", "out of the shop: " .. L.where())
    L.check(Objects.at(6, 14) == nil, "the FISHER has left the Gym door")
    travel(6, 14)
    shot("gym-door")
    L.step("up")
    L.wait(50)
    L.check(L.session().map == "FR_MAHOGANY_GYM", "Mahogany's Gym is open: " .. L.where())
    shot("gym")
    L.check(ctx.var("VAR_MAP_SCENE_MAHOGANY_TOWN") == 0 and not ctx.flag("FLAG_RADIO_TOWER_TAKEOVER"), "the broadcast waits for Pryce's badge")
    L.check(game:saveGame() ~= false, "saved")
    return L.finish()
  end

  ------------------------------------------------------------------ after: CONTINUE
  if phase == "after" then
    -- The toll gate (reached by warp: Route 43 is plain walking): the Rockets are gone, an officer gives TM36.
    warpTo("FR_ROUTE_43", 16, 37)
    local money = L.session().money
    L.step("up")
    L.wait(40)
    scene("gate-after")
    L.check(L.session().money == money, "no toll any more")
    L.check(Objects.at(5, 5) == nil and Objects.at(3, 5) ~= nil, "one man at the gate: the officer")
    travel(4, 5)
    talk("left")
    local officer = scene("officer")
    has(officer, "I got chased from my post by these thugs in black.")
    L.check(count("TM36") == 1, "TM36 from the officer")
    -- The Lake (by warp): its fishermen and trainers are back, Lance and the GYARADOS are not.
    warpTo("FR_LAKE_OF_RAGE", 21, 29)
    shot("lake-after")
    L.check(Objects.at(24, 26) ~= nil and Objects.at(30, 23) ~= nil, "the Lake's fishermen are back")
    L.check(Objects.at(21, 28) == nil and Objects.at(18, 22) == nil, "no Lance, no RED GYARADOS")
    -- B2F and B3F (by warp): empty, the doors open.
    warpTo("FR_TEAM_ROCKET_BASE_B2F", 14, 14)
    shot("b2f-after")
    L.check(Collision.isWalkable(14, 12) and Objects.at(7, 5) == nil and Objects.at(5, 13) == nil, "B2F: the door open, no ELECTRODE, no Lance")
    travel(14, 11)
    L.check(not L.event(), "nobody stops the player in the transmitter room")
    warpTo("FR_TEAM_ROCKET_BASE_B3F", 10, 10)
    shot("b3f-after")
    travel(10, 7)
    L.check(not L.event() and Objects.at(8, 3) == nil and Objects.at(7, 2) == nil, "B3F: the office open and empty")
    return L.finish()
  end
  L.finish()
end
