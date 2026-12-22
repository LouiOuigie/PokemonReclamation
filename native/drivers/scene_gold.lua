-- scene: gold-rival (Gold at Violet City, at the Olivine Lighthouse door, on Victory Road, at the Plateau)
-- Starts: scenario violetcity, route40 (the Lighthouse trigger armed by hand), victoryroad (put on
-- Victory Road below the north mouth, not walked through the cave).
--   violet    the lane scene with the two other starters (variables set by hand), then from the
--             start: FALKNER, ELM's aide and the EGG, the scene, a loss (white-out), the scene
--             again, a win, leaving and returning, SAVE
--   olivine   the Lighthouse door the same way: two starters, a loss, a win, returning, SAVE
--   victory   the two trigger tiles and three starters, a loss, a win, out of the north mouth, on
--             foot to the Plateau's POKeMON CENTER where GOLD waits, SAVE
--   *-continue  CONTINUE: GOLD is where the ROM hack leaves him
-- Does not cover: the walk from Route 26 through Victory Road, the summit and Champion scenes
-- with GOLD (the League's and the Masters' drivers), a full party at ELM's aide.
-- Run: tools/native.py run scene_gold     pictures: tools/native.py sheet .tbd/native/scene_gold
-- phases: violet violet-continue olivine olivine-continue victory victory-continue
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_gold-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Message = require("src.ui.game3.message")
  local Battle = require("src.core.game3.battle")
  local Pokemon = require("src.core.game3.pokemon")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Bag = require("src.core.game3.bag")
  local ctx

  local PHASES = { violet = 1, ["violet-continue"] = 2, olivine = 3, ["olivine-continue"] = 4, victory = 5, ["victory-continue"] = 6 }
  local shots = 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%d%02d-%s.png"):format(PHASES[phase], shots, name))
  end
  local function at(map, x, y) return L.session().map == map and (not x or (Player.cellX == x and Player.cellY == y)) end
  local function team(party)
    local out = {}
    for i, mon in ipairs(party) do out[i] = Pokemon.name(mon.species) .. " " .. mon.level end
    return table.concat(out, ", ")
  end
  local GOLD = nil -- OBJ_EVENT_GFX_GOLD, set once ctx is there
  local function gfx(eo) return tonumber(eo.def and (eo.def.graphics or eo.def.graphicsId)) or tonumber(eo.graphicsId) end
  -- Gold, when he is on this map and can be seen: his object.
  local function gold()
    for _, lid in ipairs(Objects._order) do
      local eo = Objects._byId[lid]
      if eo and eo.visible and not eo.hidden and gfx(eo) == GOLD then return eo end
    end
  end
  local function goldAt() local eo = gold() return eo and ("%d,%d %s"):format(eo.cellX, eo.cellY, tostring(eo.facing)) or "nowhere" end
  local function quiet() return not L.event() and not L.busy() end
  local function talk(answer, limit) return L.through(quiet, answer, limit) end
  local function notes(lines) for _, l in ipairs(lines) do L.note("said: " .. l:gsub("\n", " / ")) end end

  -- Whatever interrupted a walk: a trainer who saw the player, a script. Battles are won.
  local function handleEvent()
    L.through(function() return Battle.isActive() or not L.event() end, "a", 3000, true)
    if Battle.isActive() then
      L.winBattle()
      talk()
    end
    L.settle()
  end
  local function travel(tx, ty)
    for _ = 1, 12 do
      local r = L.goTo(tx, ty, true)
      if r == "there" or r == "map" then L.settle() return r end
      if r == "event" then handleEvent() else L.wait(30) end
    end
    L.shot("stuck-walk.png")
    return L.check(false, ("walked to %d,%d (at %s)"):format(tx, ty, L.where()))
  end
  -- Stand on x,y and take one step that changes the map (a door, a mat, a cave mouth).
  local function through(x, y, direction, wantMap)
    travel(x, y)
    L.step(direction)
    L.settle()
    return L.check(L.session().map == wantMap, ("went %s from %d,%d into %s (at %s)"):format(direction, x, y, wantMap, L.where()))
  end

  -- Gold's battle from its opening to the field. Returns true when the player is back on the field.
  local function battle(label, wantTeam, how)
    local st, pic = L.trainerOpening()
    L.wait(60) -- his longer name is still being typed when L.trainerOpening returns
    shot(label .. "-battle-opens")
    if not L.check(st ~= nil, label .. ": the battle opens with GOLD standing") then return end
    L.check(pic == 148, ("%s: GOLD wears picture 148 (%s)"):format(label, tostring(pic)))
    L.check(L.said(L.lines(), "POKéMON TRAINER GOLD would like to battle!"), label .. ": he is announced as POKéMON TRAINER GOLD")
    L.check(team(st.foeParty) == wantTeam, ("%s: his team is %s (wanted %s)"):format(label, team(st.foeParty), wantTeam))
    if how == "lose" then
      L.loseBattle(function() shot(label .. "-battle-command") end)
    else
      L.winBattle(function() shot(label .. "-battle-command") end)
    end
  end

  local Fade = require("src.ui.game3.fade")
  -- After a lost battle: to the field somewhere else, the screen lit again, healed.
  local Rush = require("src.ui.game3.whiteout_rush")
  local function whiteOut(from)
    for _ = 1, 3000 do
      if Rush.phase() == "wait" then break end
      if Battle.isActive() then L.tap("a") L.wait(20) else L.wait(1) end
    end
    shot("scurried")
    L.check(Rush.phase() == "wait" and tostring(Rush.text()):find("scurried", 1, true) ~= nil, "the white-out text before the POKeMON CENTER")
    L.tap("a")
    L.wait(120)
    L.through(function() return quiet() and not Rush.isActive() and not at(from) and not Fade.isActive() end, "a", 9000)
    L.settle()
    notes(L.lines())
    shot("whited-out")
    local lead = L.session().party[1]
    L.check(lead.hp == lead.maxHp, ("healed after the white-out (%d/%d)"):format(lead.hp, lead.maxHp))
  end
  local Map = require("src.core.game3.map")
  local function teleport(map, x, y, facing)
    Map.load(nil, game, map, { x = x, y = y, facing = facing })
    L.wait(40)
    L.settle()
  end

  ------------------------------------------------------------------ Violet City
  local VIOLET_AFTER = { "GOLD: That was great!", "Somebody saw people", "in black uniforms down south, near", "AZALEA TOWN.",
    "Aren't those the guys who robbed you? I'm going to go take a look.", "Race you there, LOUIE!" }
  local VIOLET_BEFORE = { "GOLD: LOUIE! Wait up!", "GOLD: Leaving already? So you've got the ZEPHYRBADGE too!", "I got mine this morning!",
    "FALKNER's birds were tough, but my team's grown a lot since the LAB.", "Come on, let me show you!" }

  -- Step into the exit lane at column x (14 or 15) and play the scene up to the battle.
  local function violetScene(label, x, wantTeam, how, before)
    travel(x, 35)
    L.check(goldAt() == (before or "nowhere"), ("%s: GOLD before the trigger: %s (wanted %s)"):format(label, goldAt(), before or "nowhere"))
    L.lines()
    L.step("down")
    L.untilText("Wait up!")
    shot(label .. "-wait-up")
    L.check(at("FR_VIOLET_CITY", x, 36), label .. ": the scene starts on the lane tile " .. L.where())
    L.check(goldAt() == ("%d,35 left"):format(x + 8), label .. ": GOLD appears 8 tiles east on row 35, facing west (" .. goldAt() .. ")")
    L.untilText("Leaving already")
    shot(label .. "-gold-arrived")
    L.check(goldAt() == ("%d,35 down"):format(x) and Player.facing == "up",
      ("%s: GOLD ran in and stands above the player, face to face (%s, player %s)"):format(label, goldAt(), tostring(Player.facing)))
    L.through(function() return Battle.isActive() end, "a", 3000, true)
    L.saidInOrder(L.lines(), VIOLET_BEFORE, label .. ": GOLD's words before the battle")
    battle(label, wantTeam, how)
  end
  local function violetWon(label, x)
    L.untilText("That was great")
    shot(label .. "-after-battle")
    L.check(goldAt() == ("%d,35 down"):format(x), label .. ": GOLD still stands above the player after the battle (" .. goldAt() .. ")")
    -- his exit: one step aside, then south down the other column of the lane
    local far, seen, seen38 = 0, nil, nil
    L.through(function()
      local eo = gold()
      if eo and eo.cellY > far then far = eo.cellY; seen = eo.cellX end
      if eo and eo.cellY == 38 and not seen38 then seen38 = true; shot(label .. "-gold-leaving") end
      return not L.event()
    end, "a", 3000, true)
    L.settle()
    local lines = L.lines()
    L.check(L.said(lines, "Whoa! You're still way ahead of me!"), label .. ": his line on losing")
    L.saidInOrder(lines, VIOLET_AFTER, label .. ": GOLD's words after the battle")
    L.check(seen == (x == 14 and 15 or 14) and far >= 41,
      ("%s: he left down column %s to row %d (the other column of the lane)"):format(label, tostring(seen), far))
    shot(label .. "-gold-gone")
    L.check(gold() == nil and ctx.flag("FLAG_HIDE_VIOLET_CITY_GOLD") and ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 3,
      label .. ": GOLD is gone, his flag is set, the scene is over (VAR_MAP_SCENE_VIOLET_CITY 3)")
    L.check(quiet() and at("FR_VIOLET_CITY", x, 36), label .. ": the player can walk again, at " .. L.where())
  end

  local function violetQuick(starter, x, wantTeam)
    local label = "starter" .. starter
    ctx.setVar("VAR_JOHTO_STARTER", starter)
    -- as VioletCity_Gym_EventScript_DefeatedFalkner leaves it
    ctx.setFlag("FLAG_JOHTO_BADGE01_GET", true)
    -- ...and as ELM's aide leaves it once the EGG is given
    ctx.setVar("VAR_MAP_SCENE_VIOLET_CITY", 2)
    violetScene(label, x, wantTeam, "win")
    violetWon(label, x)
  end

  local function violet()
    if not L.startScenario("violetcity") then return end
    ctx = L.tbd().ctx
    GOLD = ctx.C.event_objects.OBJ_EVENT_GFX_GOLD
    -- 1. The teams for the two other starters (Falkner's defeat set by hand).
    violetQuick(2, 15, "PIDGEY 12, CYNDAQUIL 15")
    L.restartScenario("violetcity")
    violetQuick(1, 14, "PIDGEY 12, CHIKORITA 15")

    -- 2. From the start as played: no scene before Falkner, the Gym, the scene, a loss, the scene again.
    L.restartScenario("violetcity")
    shot("start")
    L.check(ctx.var("VAR_JOHTO_STARTER") == 0 and ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 0 and not ctx.flag("FLAG_JOHTO_BADGE01_GET"),
      "the start: CYNDAQUIL chosen, no ZEPHYRBADGE, GOLD's scene not armed")
    through(21, 20, "up", "FR_VIOLET_CITY_GYM")
    shot("gym")
    travel(5, 2)
    L.face("up")
    L.tap("a")
    L.wait(20)
    L.check(L.event(), "FALKNER answers")
    handleEvent()
    talk()
    shot("falkner-beaten")
    L.check(ctx.flag("FLAG_JOHTO_BADGE01_GET") and ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 1 and Bag.has(L.session().bag, ctx.item("TM40"), 1),
      "FALKNER beaten in his Gym: the ZEPHYRBADGE, TM40 (VAR_MAP_SCENE_VIOLET_CITY 1)")
    travel(4, 14)
    L.step("down")
    if at("FR_VIOLET_CITY_GYM") then L.step("down") end
    -- ELM's aide hurries in with the EGG (not GOLD's scene, but it stands between him and FALKNER)
    local party = #L.session().party
    L.untilText("There you are")
    shot("aide")
    talk()
    L.settle()
    local aide = L.lines()
    L.saidInOrder(aide, { "LOUIE! There you are!", "PROF. ELM's aide. So you beat", "received the EGG", "We're all rooting for you" },
      "ELM's aide gives the EGG")
    shot("aide-gone")
    L.check(at("FR_VIOLET_CITY") and #L.session().party == party + 1 and ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 2,
      "out of the Gym with the EGG: GOLD's scene armed (VAR_MAP_SCENE_VIOLET_CITY 2) " .. L.where())
    local money = L.session().money
    violetScene("lose", 15, "PIDGEY 12, TOTODILE 15", "lose")
    -- A loss whites out, as any trainer battle; the scene plays again.
    whiteOut("FR_VIOLET_CITY")
    L.check(at("FR_VIOLET_CITY_POKEMON_CENTER_1F"), "the loss whites out to VIOLET's POKeMON CENTER: " .. L.where())
    L.check(ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 2, "the scene is still armed after the loss")
    L.note(("money %d -> %d; party hp %d/%d; GOLD's flag hidden=%s"):format(money, L.session().money, L.session().party[1].hp,
      L.session().party[1].maxHp, tostring(ctx.flag("FLAG_HIDE_VIOLET_CITY_GOLD"))))
    travel(7, 8)
    L.step("down")
    L.settle()
    L.check(at("FR_VIOLET_CITY"), "out of the POKeMON CENTER: " .. L.where())
    L.check(goldAt() == "30,21 left", "after the loss GOLD stands at his map position (his flag stays cleared): " .. goldAt())
    shot("outside-after-loss")
    violetScene("again", 14, "PIDGEY 12, TOTODILE 15", "win", "30,21 left")
    violetWon("again", 14)

    -- 3. He does not come back: the trigger tiles, leaving the map and returning.
    L.step("up")
    L.step("right")
    L.step("down")
    L.wait(30)
    L.check(quiet() and at("FR_VIOLET_CITY", 15, 36) and gold() == nil, "stepping on the other lane tile starts nothing")
    through(31, 31, "up", "FR_VIOLET_CITY_POKEMON_CENTER_1F")
    travel(7, 8)
    L.step("down")
    L.settle()
    travel(14, 35)
    L.step("down")
    L.wait(30)
    shot("back-at-the-lane")
    L.check(quiet() and at("FR_VIOLET_CITY", 14, 36) and gold() == nil, "after leaving the city and returning: no GOLD, no scene")
    L.saveGame()
    shot("saved")
  end

  local function violetContinue()
    if not L.boot("continue") then return end
    ctx = L.tbd().ctx
    GOLD = ctx.C.event_objects.OBJ_EVENT_GFX_GOLD
    shot("continued")
    L.check(at("FR_VIOLET_CITY", 14, 36) and ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 3 and ctx.flag("FLAG_HIDE_VIOLET_CITY_GOLD") and gold() == nil,
      "continued at the lane: the scene is over and GOLD is not there (" .. L.where() .. ")")
    L.step("up")
    L.step("right")
    L.step("down")
    L.wait(30)
    L.check(quiet() and at("FR_VIOLET_CITY", 15, 36) and gold() == nil, "the lane tiles start nothing after CONTINUE")
    shot("lane-after-continue")
  end

  ------------------------------------------------------------------ Olivine: the Lighthouse door
  local OLIVINE_BEFORE = { "GOLD: LOUIE! Wait up!", "GOLD: Phew! I ran all the way from", "I heard JASMINE, the GYM LEADER, is",
    "I got the FOGBADGE too, you know.", "Before you go in, let's see whose" }
  local OLIVINE_AFTER = { "GOLD: You really are tough,", "I've got some training to do before", "Go see that sick POKéMON." }
  local OLIVINE_TEAM = "PIDGEOTTO 30, AIPOM 30, POLIWHIRL 31, "
  local LASTS = { [0] = "CROCONAW 33", [1] = "BAYLEEF 33", [2] = "QUILAVA 33" }

  local function olivineScene(label, starter, how, before)
    ctx.setVar("VAR_JOHTO_STARTER", starter)
    travel(29, 29)
    L.check(goldAt() == (before or "nowhere"), ("%s: GOLD before the trigger: %s (wanted %s)"):format(label, goldAt(), before or "nowhere"))
    L.lines()
    L.step("up")
    L.untilText("Wait up!")
    shot(label .. "-wait-up")
    L.check(at("FR_OLIVINE_CITY", 29, 28), label .. ": the scene starts at the Lighthouse door " .. L.where())
    L.untilText("Phew!")
    shot(label .. "-gold-arrived")
    L.check(goldAt():find("28,28", 1, true) ~= nil and Player.facing == "left",
      ("%s: GOLD ran in and stands beside the player (%s, player %s)"):format(label, goldAt(), tostring(Player.facing)))
    L.through(function() return Battle.isActive() end, "a", 3000, true)
    L.saidInOrder(L.lines(), OLIVINE_BEFORE, label .. ": GOLD's words before the battle")
    battle(label, OLIVINE_TEAM .. LASTS[starter], how)
    if how == "lose" then return end
    L.untilText("You really are tough")
    shot(label .. "-after-battle")
    local far = 99
    L.through(function()
      local eo = gold()
      if eo and eo.cellX < far then far = eo.cellX end
      return not L.event()
    end, "a", 3000, true)
    L.settle()
    local lines = L.lines()
    L.check(L.said(lines, "Argh! Beaten again!"), label .. ": his line on losing")
    L.saidInOrder(lines, OLIVINE_AFTER, label .. ": GOLD's words after the battle")
    shot(label .. "-gold-gone")
    L.check(far <= 22 and gold() == nil and ctx.flag("FLAG_HIDE_OLIVINE_CITY_GOLD") and ctx.var("VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD") == 1,
      ("%s: GOLD left westward (to column %d) and the scene is over"):format(label, far))
    L.check(quiet() and at("FR_OLIVINE_CITY", 29, 28), label .. ": the player can walk again, at " .. L.where())
  end
  local function olivineStart()
    if not L.startScenario("route40") then return false end
    ctx = L.tbd().ctx
    GOLD = ctx.C.event_objects.OBJ_EVENT_GFX_GOLD
    -- route40 starts after the battle; arm it as route38's start has it
    ctx.setVar("VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD", 0)
    return true
  end

  local function olivine()
    if not olivineStart() then return end
    olivineScene("starter1", 1, "win")
    L.restartScenario("route40")
    ctx.setVar("VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD", 0)
    olivineScene("starter2", 2, "win")
    L.restartScenario("route40")
    ctx.setVar("VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD", 0)
    shot("start")
    olivineScene("lose", 0, "lose")
    whiteOut("FR_OLIVINE_CITY")
    L.check(at("FR_OLIVINE_CITY_POKEMON_CENTER_1F"), "the loss whites out to OLIVINE's POKeMON CENTER: " .. L.where())
    L.check(ctx.var("VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD") == 0, "the scene is still armed after the loss")
    travel(7, 8)
    L.step("down")
    L.settle()
    L.check(at("FR_OLIVINE_CITY"), "out of the POKeMON CENTER: " .. L.where())
    shot("outside-after-loss")
    L.check(goldAt() == "21,22 right", "after the loss GOLD stands at his map position (his flag stays cleared): " .. goldAt())
    olivineScene("again", 0, "win", "21,22 right")
    -- he does not come back: the tile again, the Lighthouse and out
    L.step("down")
    L.step("up")
    L.wait(30)
    L.check(quiet() and at("FR_OLIVINE_CITY", 29, 28) and gold() == nil, "stepping on the tile again starts nothing")
    L.step("up")
    if not at("FR_OLIVINE_LIGHTHOUSE_1F") then L.step("up") end
    L.settle()
    L.check(at("FR_OLIVINE_LIGHTHOUSE_1F"), "into the Lighthouse: " .. L.where())
    shot("lighthouse")
    L.step("down")
    if not at("FR_OLIVINE_CITY") then L.step("down") end
    L.settle()
    travel(29, 29)
    travel(29, 28)
    L.wait(30)
    shot("back-at-the-door")
    L.check(quiet() and at("FR_OLIVINE_CITY", 29, 28) and gold() == nil, "out of the Lighthouse again: no GOLD, no scene")
    L.saveGame()
  end

  local function olivineContinue()
    if not L.boot("continue") then return end
    ctx = L.tbd().ctx
    GOLD = ctx.C.event_objects.OBJ_EVENT_GFX_GOLD
    shot("continued")
    L.check(at("FR_OLIVINE_CITY", 29, 28) and ctx.var("VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD") == 1
      and ctx.flag("FLAG_HIDE_OLIVINE_CITY_GOLD") and gold() == nil, "continued at the door: GOLD is not there " .. L.where())
    L.step("down")
    L.step("up")
    L.wait(30)
    L.check(quiet() and at("FR_OLIVINE_CITY", 29, 28) and gold() == nil, "the tile starts nothing after CONTINUE")
    shot("door-after-continue")
  end

  ------------------------------------------------------------------ Victory Road and the Plateau
  local VICTORY_BEFORE = { "GOLD: LOUIE! Hey! Wait up!", "GOLD: I knew I'd catch you here!", "Eight BADGES each, and the LEAGUE",
    "I've got a whole new team.", "Before the ELITE FOUR, I want to", "One last time." }
  local VICTORY_AFTER = { "GOLD: That settles it.", "You know, when we both got our", "Go show them it wasn't luck.", "I'll be at the PLATEAU." }
  local VICTORY_TEAM = "UMBREON 54, PIDGEOT 54, SUDOWOODO 55, HERACROSS 55, POLITOED 56, "
  local VLASTS = { [0] = "FERALIGATR 57", [1] = "MEGANIUM 57", [2] = "TYPHLOSION 57" }
  local ROAD = "FR_VICTORY_ROAD_JOHTO"

  local function victoryScene(label, starter, x, how)
    ctx.setVar("VAR_JOHTO_STARTER", starter)
    teleport(ROAD, x, 10, "up")
    L.check(at(ROAD, x, 10) and gold() == nil, label .. ": below the north mouth, no GOLD in sight " .. L.where() .. " " .. goldAt())
    L.lines()
    L.step("up")
    L.untilText("Wait up!")
    shot(label .. "-wait-up")
    L.check(at(ROAD, x, 9), label .. ": the scene starts on the trigger tile " .. L.where())
    L.untilText("catch you here")
    shot(label .. "-gold-arrived")
    L.check(goldAt() == ("%d,10 up"):format(x) and Player.facing == "down",
      ("%s: GOLD caught up from below, face to face (%s, player %s)"):format(label, goldAt(), tostring(Player.facing)))
    L.through(function() return Battle.isActive() end, "a", 3000, true)
    L.saidInOrder(L.lines(), VICTORY_BEFORE, label .. ": GOLD's words before the battle")
    battle(label, VICTORY_TEAM .. VLASTS[starter], how)
    if how == "lose" then return end
    L.untilText("That settles it")
    shot(label .. "-after-battle")
    local top = 99
    L.through(function()
      local eo = gold()
      if eo and eo.cellY < top then top = eo.cellY end
      return not L.event()
    end, "a", 3000, true)
    L.settle()
    local lines = L.lines()
    L.check(L.said(lines, "I really thought I had you."), label .. ": his line on losing")
    L.saidInOrder(lines, VICTORY_AFTER, label .. ": GOLD's words after the battle")
    shot(label .. "-gold-gone")
    L.check(top <= 7 and gold() == nil and ctx.flag("FLAG_HIDE_VICTORY_ROAD_GOLD") and ctx.var("VAR_MAP_SCENE_VICTORY_ROAD_JOHTO") == 1,
      ("%s: GOLD walked out north (to row %d) and the scene is over"):format(label, top))
    L.check(quiet() and at(ROAD, x, 9), label .. ": the player can walk again, at " .. L.where())
  end

  local function victoryStart()
    if not L.startScenario("victoryroad") then return false end
    ctx = L.tbd().ctx
    GOLD = ctx.C.event_objects.OBJ_EVENT_GFX_GOLD
    return true
  end

  local GOOD_LUCK = { "GOLD: This is it, LOUIE.", "Everything since NEW BARK TOWN", "Good luck. I mean it!" }
  local CENTER = "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F"
  local function goodLuck(label)
    local eo = gold()
    L.check(eo ~= nil and eo.cellX == 3 and eo.cellY == 3, label .. ": GOLD waits in the Plateau's POKeMON CENTER (" .. goldAt() .. ")")
    travel(3, 4)
    L.face("up")
    L.lines()
    L.tap("a")
    L.untilText("This is it")
    shot(label .. "-good-luck")
    talk()
    L.saidInOrder(L.lines(), GOOD_LUCK, label .. ": GOLD's send-off")
  end

  local function victory()
    if not victoryStart() then return end
    victoryScene("starter1", 1, 13, "win")
    L.restartScenario("victoryroad")
    victoryScene("starter2", 2, 14, "win")
    L.restartScenario("victoryroad")
    shot("start")
    victoryScene("lose", 0, 14, "lose")
    whiteOut(ROAD)
    L.note("the loss on Victory Road whites out to " .. L.where())
    L.check(ctx.var("VAR_MAP_SCENE_VICTORY_ROAD_JOHTO") == 0, "the scene is still armed after the loss")
    victoryScene("again", 0, 14, "win")
    -- the tiles again
    L.step("down")
    L.step("up")
    L.wait(30)
    L.check(quiet() and at(ROAD, 14, 9) and gold() == nil, "stepping on the tile again starts nothing")
    travel(14, 7)
    L.step("up")
    L.settle()
    L.check(at("FR_ROUTE_23"), "out of the north mouth: " .. L.where())
    shot("route23")
    -- on foot north to the Plateau
    for _ = 1, 4 do
      if at("FR_INDIGO_PLATEAU_EXTERIOR") then break end
      for x = 2, 22 do
        if L.goTo(x, 0, true) == "there" then break end
      end
      L.step("up")
      L.settle()
    end
    if L.check(at("FR_INDIGO_PLATEAU_EXTERIOR"), "walked up to the Plateau: " .. L.where()) then
      travel(11, 7)
      L.step("up")
      L.settle()
    else
      teleport(CENTER, 11, 15, "up")
    end
    L.check(at(CENTER), "into the Plateau's POKeMON CENTER: " .. L.where())
    shot("center")
    goodLuck("plateau")
    -- leave and come back: still there, and not on Victory Road
    travel(11, 15)
    L.step("down")
    L.step("down")
    L.settle()
    L.check(at("FR_INDIGO_PLATEAU_EXTERIOR") and gold() == nil, "outside: no GOLD " .. L.where() .. " " .. goldAt())
    L.step("up")
    L.settle()
    goodLuck("return")
    teleport(ROAD, 14, 10, "up")
    L.step("up")
    L.wait(30)
    L.check(quiet() and gold() == nil, "back on Victory Road: no GOLD, no scene")
    teleport(CENTER, 3, 4, "up")
    L.saveGame()
  end

  local function victoryContinue()
    if not L.boot("continue") then return end
    ctx = L.tbd().ctx
    GOLD = ctx.C.event_objects.OBJ_EVENT_GFX_GOLD
    shot("continued")
    L.check(at(CENTER, 3, 4), "continued in the Plateau's POKeMON CENTER: " .. L.where())
    goodLuck("continued")
    teleport(ROAD, 14, 10, "up")
    L.step("up")
    L.wait(30)
    shot("road-after-continue")
    L.check(quiet() and gold() == nil, "Victory Road after CONTINUE: no GOLD, no scene")
  end

  local PLAY = { violet = violet, ["violet-continue"] = violetContinue, olivine = olivine, ["olivine-continue"] = olivineContinue,
    victory = victory, ["victory-continue"] = victoryContinue }
  PLAY[phase]()
  L.finish()
end
