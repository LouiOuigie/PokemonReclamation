-- scene: gold-rival (Gold at Violet City, at the Olivine Lighthouse door, on Victory Road, at the Plateau)
-- phases: violet violet-continue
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

  ------------------------------------------------------------------ Violet City
  local VIOLET_AFTER = { "GOLD: That was great!", "Somebody saw people", "in black uniforms down south, near", "AZALEA TOWN.",
    "Aren't those the guys who robbed you? I'm going to go take a look.", "Race you there, LOUIE!" }
  local VIOLET_BEFORE = { "GOLD: LOUIE! Wait up!", "GOLD: Leaving already? So you've got the ZEPHYRBADGE too!", "I got mine this morning!",
    "FALKNER's birds were tough, but my team's grown a lot since the LAB.", "Come on, let me show you!" }

  -- Step into the exit lane at column x (14 or 15) and play the scene up to the battle.
  local function violetScene(label, x, wantTeam, how)
    travel(x, 35)
    L.check(gold() == nil, label .. ": GOLD is not in sight before the trigger (" .. goldAt() .. ")")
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
    local far, seen = 0, nil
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
    L.check(gold() == nil and ctx.flag("FLAG_HIDE_VIOLET_CITY_GOLD") and ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 2,
      label .. ": GOLD is gone, his flag is set, the scene is over (VAR_MAP_SCENE_VIOLET_CITY 2)")
    L.check(quiet() and at("FR_VIOLET_CITY", x, 36), label .. ": the player can walk again, at " .. L.where())
  end

  local function violetQuick(starter, x, wantTeam)
    local label = "starter" .. starter
    ctx.setVar("VAR_JOHTO_STARTER", starter)
    -- as VioletCity_Gym_EventScript_DefeatedFalkner leaves it
    ctx.setFlag("FLAG_JOHTO_BADGE01_GET", true)
    ctx.setVar("VAR_MAP_SCENE_VIOLET_CITY", 1)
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
      "FALKNER beaten in his Gym: the ZEPHYRBADGE, TM40, and GOLD's scene armed (VAR_MAP_SCENE_VIOLET_CITY 1)")
    travel(4, 14)
    L.step("down")
    if at("FR_VIOLET_CITY_GYM") then L.step("down") end
    L.settle()
    L.check(at("FR_VIOLET_CITY"), "out of the Gym: " .. L.where())
    local money = L.session().money
    violetScene("lose", 15, "PIDGEY 12, TOTODILE 15", "lose")
    -- A loss whites out, as any trainer battle; the scene plays again.
    L.through(function() return quiet() and not at("FR_VIOLET_CITY") end, "a", 6000)
    L.settle()
    local lines = L.lines()
    notes(lines)
    shot("whited-out")
    L.check(at("FR_VIOLET_CITY_POKEMON_CENTER_1F"), "the loss whites out to VIOLET's POKeMON CENTER: " .. L.where())
    L.check(ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 1, "the scene is still armed after the loss")
    L.note(("money %d -> %d; party hp %d/%d; GOLD's flag hidden=%s"):format(money, L.session().money, L.session().party[1].hp,
      L.session().party[1].maxHp, tostring(ctx.flag("FLAG_HIDE_VIOLET_CITY_GOLD"))))
    travel(7, 8)
    L.step("down")
    L.settle()
    L.check(at("FR_VIOLET_CITY"), "out of the POKeMON CENTER: " .. L.where())
    L.note("after the loss GOLD is at " .. goldAt())
    shot("outside-after-loss")
    violetScene("again", 14, "PIDGEY 12, TOTODILE 15", "win")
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
    L.check(at("FR_VIOLET_CITY", 14, 36) and ctx.var("VAR_MAP_SCENE_VIOLET_CITY") == 2 and ctx.flag("FLAG_HIDE_VIOLET_CITY_GOLD") and gold() == nil,
      "continued at the lane: the scene is over and GOLD is not there (" .. L.where() .. ")")
    L.step("up")
    L.step("right")
    L.step("down")
    L.wait(30)
    L.check(quiet() and at("FR_VIOLET_CITY", 15, 36) and gold() == nil, "the lane tiles start nothing after CONTINUE")
    shot("lane-after-continue")
  end

  if phase == "probe" then
    -- walkable tiles of the maps on the way (a development aid)
    L.startScenario("victoryroad")
    local Map = require("src.core.game3.map")
    local Collision = require("src.core.game3.collision")
    local out = io.open(os.getenv("POKEPORT_SHOT_DIR") .. "/probe.txt", "w")
    for _, m in ipairs({ { "FR_OLIVINE_CITY", 13, 22, 40, 36 }, { "FR_ROUTE_39", 10, 30, 20, 36 }, { "FR_VICTORY_ROAD_JOHTO", 14, 10, 22, 72 },
      { "FR_INDIGO_PLATEAU_EXTERIOR", 11, 7, 24, 20 }, { "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 11, 15, 25, 18 }, { "FR_VICTORY_ROAD_GATE", 8, 9, 17, 12 } }) do
      local ok, err = pcall(Map.load, nil, game, m[1], { x = m[2], y = m[3], facing = "up" })
      L.wait(60)
      out:write(("== %s %s at %s\n"):format(m[1], tostring(ok and "ok" or err), L.where()))
      for y = 0, m[5] - 1 do
        local row = {}
        for x = 0, m[4] - 1 do
          local w = Collision.isWalkable(x, y)
          row[#row + 1] = (Collision._warps and Collision._warps[y * 1024 + x]) and "W" or (Objects.at(x, y) and "o") or (w and "." or "#")
        end
        out:write(("%02d %s\n"):format(y, table.concat(row)))
      end
    end
    out:close()
  elseif phase == "violet" then violet()
  elseif phase == "violet-continue" then violetContinue() end
  L.finish()
end
