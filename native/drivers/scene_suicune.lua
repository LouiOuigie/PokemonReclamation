-- scene: suicune (the Burned Tower's release, SUICUNE's sightings, the WISE TRIO, TIN TOWER 1F, the roamers)
-- Starts: scenarios route37 (the beasts still asleep), route40 (the sightings) and tintower
-- (CLEAR BELL in hand), each a new game, then CONTINUE.
--   story:  the release in the BURNED TOWER, EUSINE; the sightings in CIANWOOD (with EUSINE's
--           battle), ROUTE 42, ROUTE 36 and round again; the WISE TRIO and KOJI; TIN TOWER 1F
--           with RAIKOU and ENTEI looking in, SUICUNE run from, talked to again and caught; in a
--           second game SUICUNE knocked out.
--   roam:   in the grass: RAIKOU and ENTEI are met, run from (HP and status kept, the beast moves
--           off), one caught, one knocked out; SAVE with one hurt and both loose.
--   resume: CONTINUE: the beasts are as they were.
-- Does not cover: walking from each place to the next (the player is placed beside each), where
-- the beasts wander as the player travels, the Pokedex's area page.
-- Cheats: trainers' and SUICUNE's HP set to 1 to win; MASTER BALL; a beast is put on the player's
-- route before looking for it.
-- Run: tools/native.py run scene_suicune    pictures: tools/native.py sheet .tbd/native/scene_suicune
-- phases: story roam resume
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Battle = require("src.core.game3.battle")
  local Map = require("src.core.game3.map")
  local MapCatalog = require("src.import.gba.map_catalog")
  local Bag = require("src.core.game3.bag")
  local BagMenu = require("src.ui.game3.bag_menu")
  local Ui = require("src.core.game3.battle.ui")
  local Message = require("src.ui.game3.message")
  local Collision = require("src.core.game3.collision")
  local Field = require("src.core.game3.field_semantics")
  local shots = phase == "roam" and 200 or phase == "resume" and 300 or 0
  local function shot(name) shots = shots + 1 L.shot(("%03d-%s.png"):format(shots, name)) end
  local ctx, C
  local function flag(name) return ctx.flag(name) and true or false end
  local function var(name) return ctx.var(name) end
  local function load(map, x, y, facing)
    Map.load(nil, game, MapCatalog.pretToEngine(map), { x = x, y = y, facing = facing or "up" })
    L.wait(60)
    L.repel()
  end
  local function objectAt(x, y)
    for _, o in pairs(Objects._byId) do
      if o.cellX == x and o.cellY == y and not o.hidden and o.visible ~= false then return o end
    end
  end
  local heard = {}
  local function hear(said) for _, line in ipairs(said) do heard[#heard + 1] = line end return said end
  -- Win the battle that is on: the foe at its last point, the four moves in turn (KOJI's FLAREON
  -- takes no harm from fire), PP kept up.
  local function win()
    for turn = 1, 80 do
      if not L.toCommand() then return true end
      L.foeToOneHp()
      L.healPlayer()
      local mon = Battle.getState().player.mon
      for i = 1, 4 do mon.pp[i] = 10 end
      local slot = (turn - 1) % 4 + 1
      while not mon.moves[slot] or mon.moves[slot] == 0 do slot = slot % 4 + 1 end
      L.useMove(slot)
    end
    return L.check(false, "the battle was won within 80 turns")
  end
  -- Beside the person at x,y and facing them.
  local function walkTo(x, y)
    for _, d in ipairs({ { -1, 0, "right" }, { 1, 0, "left" }, { 0, 1, "up" }, { 0, -1, "down" } }) do
      local got = L.goTo(x + d[1], y + d[2], true)
      if got == "there" then return d[3] end
      if got == "event" then return nil end
    end
    L.check(false, ("no way to %d,%d (at %s)"):format(x, y, L.where()))
  end
  -- Play whatever is going on to its end; trainers' battles on the way are won.
  local function play(tag, beats, atBattle)
    local all = {}
    for round = 1, 8 do
      local said = L.playScene(shot, tag .. (round > 1 and ("-" .. round) or ""),
        function() return Battle.isActive() or not L.event() end, beats, true)
      beats = nil
      for _, line in ipairs(said) do all[#all + 1] = line end
      if not Battle.isActive() then
        if L.settle() and not L.event() then break end
      else
        if atBattle then
          if L.check(L.trainerOpening() ~= nil, tag .. ": the battle opens") then atBattle() end
          atBattle = nil
        end
        win()
        for _, line in ipairs(L.lines()) do all[#all + 1] = line end
      end
    end
    return hear(all)
  end
  local function talk(tag, direction)
    if direction then L.face(direction) end
    L.wait(10)
    L.tap("a")
    L.wait(12)
    if not L.check(L.event(), tag .. ": somebody answers (" .. L.where() .. ")") then return {} end
    return play(tag)
  end
  -- SUICUNE's (or a beast's) battle at its first command menu.
  local function meet(tag, species, level, beats)
    local said = L.playScene(shot, tag, function() return Battle.isActive() end, beats, true)
    hear(said)
    if not L.check(L.toCommand(), tag .. ": the battle") then return nil end
    local mon = Battle.getState().enemy.mon
    L.check(mon.species == C.species[species] and mon.level == level,
      ("%s: %s, level %d"):format(tag, species, level))
    shot(tag .. "-battle")
    return Battle.getState(), said
  end
  local function finishBattle()
    for f = 1, 6000 do
      hear(L.lines())
      if not Battle.isActive() then return true end
      if f % 30 == 0 then L.tap("b") else L.wait(1) end
    end
    return L.check(false, "the battle ended")
  end
  local function run()
    for _ = 1, 60 do
      if not Battle.isActive() then break end
      if L.atCommand() then
        L.healPlayer()
        L.tap("right") L.wait(6) L.tap("down") L.wait(6) L.tap("a")
      else
        L.tap("b")
      end
      L.wait(20)
    end
    L.check(not Battle.isActive(), "got away")
  end
  local function throwMasterBall()
    local bag = L.session().bag
    local ultra = Bag.get(bag, ctx.item("ULTRA_BALL")) or 0
    if ultra > 0 then Bag.remove(bag, ctx.item("ULTRA_BALL"), ultra) end
    local poke = Bag.get(bag, ctx.item("POKE_BALL")) or 0
    if poke > 0 then Bag.remove(bag, ctx.item("POKE_BALL"), poke) end
    local great = Bag.get(bag, ctx.item("GREAT_BALL")) or 0
    if great > 0 then Bag.remove(bag, ctx.item("GREAT_BALL"), great) end
    Bag.add(bag, ctx.item("MASTER_BALL"), 1)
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
    L.tap("a") L.wait(20) L.tap("a") L.wait(20)
    finishBattle()
    L.settle(900)
  end
  local function owned(species)
    for _, mon in ipairs(L.session().party) do if mon.species == C.species[species] then return mon end end
    for _, box in pairs(L.session().storage.boxes) do
      for _, mon in pairs(box.mons) do if mon.species == C.species[species] then return mon end end
    end
  end
  local function beasts() return L.tbd().ctx.exports.roamers() end

  -- Two cells of tall grass side by side on this map, and the player put on the first.
  local function grass(map)
    load(map, 2, 2)
    for y = 0, 60 do
      for x = 0, 80 do
        if Collision.behavior(x, y) == 2 and Collision.behavior(x + 1, y) == 2 then
          load(map, x, y, "right")
          return true
        end
      end
    end
    return L.check(false, "tall grass on " .. map)
  end
  -- Walk to and fro until the beast is met.
  local function seek(index, tag)
    local r = beasts()[index]
    local other = beasts()[3 - index]
    for step = 1, 3000 do
      r.map = game.session.map
      if other.map == r.map then other.map = MapCatalog.pretToEngine("Route46") end
      Field.setVar(game.session, "repelSteps", 0)
      L.step(step % 2 == 1 and "right" or "left")
      if L.event() then
        for _ = 1, 600 do if Battle.isActive() then break end L.wait(1) end
        if not L.toCommand() then return nil end
        local st = Battle.getState()
        local mon = st.enemy.mon
        if mon.species == C.species[index == 1 and "SPECIES_RAIKOU" or "SPECIES_ENTEI"] then
          L.check(mon.level == 50, tag .. ": level 50, after " .. step .. " steps")
          shot(tag)
          return st
        end
        run() -- the route's own
      end
    end
    L.check(false, tag .. ": the beast was met in the grass")
  end

  ---------------------------------------------------------------- resume
  if phase == "resume" then
    if not L.boot("continue") then return L.finish() end
    ctx = L.tbd().ctx
    C = ctx.C
    local all = beasts()
    if not L.check(all ~= nil, "the beasts were saved") then return L.finish() end
    L.check(all[1].active and all[2].active, "both still loose")
    L.check(all[1].hp == 41 and all[1].status ~= 0, "RAIKOU as hurt as it was: " .. tostring(all[1].hp))
    if grass("Route37") then
      local st = seek(1, "resumed-raikou")
      if st then
        L.check(st.enemy.mon.hp == 41 and st.enemy.status == "PAR", "met again: 41 HP, paralysed")
        run()
      end
    end
    return L.finish()
  end

  ---------------------------------------------------------------- roam
  if phase == "roam" then
    if not L.startScenario("tintower") then return L.finish() end
    ctx = L.tbd().ctx
    C = ctx.C
    local all = beasts()
    if not L.check(all and all[1].active and all[2].active, "RAIKOU and ENTEI roam") then return L.finish() end
    if not grass("Route37") then return L.finish() end
    local st = seek(1, "raikou")
    if not st then return L.finish() end
    local personality = st.enemy.mon.personality
    st.enemy.mon.hp = 41
    st.enemy.status, st.enemy.mon.status = "PAR", "PAR"
    local from = game.session.map
    run()
    L.settle()
    L.check(all[1].active and all[1].hp == 41 and all[1].status ~= 0, "run from: its HP and status are kept")
    L.check(all[1].map ~= from, "run from: it has moved off")
    st = seek(2, "entei")
    if not st then return L.finish() end
    run()
    L.settle()
    L.check(L.saveGame(), "saved with both loose")
    st = seek(1, "raikou-again")
    if not st then return L.finish() end
    L.check(st.enemy.mon.hp == 41 and st.enemy.status == "PAR" and st.enemy.mon.personality == personality,
      "met again: the same RAIKOU, 41 HP, paralysed")
    throwMasterBall()
    L.check(not all[1].active, "caught: RAIKOU roams no more")
    local raikou = owned("SPECIES_RAIKOU")
    L.check(raikou and raikou.level == 50 and raikou.personality == personality, "caught: it is the player's")
    st = seek(2, "entei-again")
    if not st then return L.finish() end
    L.winBattle()
    L.settle()
    L.check(not all[2].active, "knocked out: ENTEI roams no more")
    load("TinTower_1F", 9, 14)
    L.wait(120)
    L.check(objectAt(7, 9) == nil and objectAt(12, 9) == nil, "neither looks into the TIN TOWER any more")
    return L.finish()
  end

  ---------------------------------------------------------------- the release
  if not L.startScenario("route37") then return L.finish() end
  ctx = L.tbd().ctx
  C = ctx.C
  L.check(not flag("FLAG_RELEASED_THE_BEASTS") and beasts() == nil, "the beasts are still asleep")
  load("BurnedTower_B1F", 10, 8)
  L.check(objectAt(7, 3) and objectAt(12, 3) and objectAt(10, 4), "three beasts lie in the basement")
  L.check(objectAt(10, 12) == nil, "no EUSINE yet")
  shot("beasts")
  L.step("up")
  if not L.event() then L.step("up") end
  L.check(L.event(), "the step wakes them: " .. L.where())
  play("release", {
    { "raikou-runs", function() local o = objectAt(7, 3) return o == nil end },
    { "suicune-runs", function() return objectAt(10, 4) == nil end },
  })
  L.check(flag("FLAG_RELEASED_THE_BEASTS"), "released")
  L.check(not objectAt(7, 3) and not objectAt(12, 3) and not objectAt(10, 4), "all three gone")
  local all = beasts()
  L.check(all and all[1].active and all[2].active and all[1].species == C.species.SPECIES_RAIKOU
    and all[2].species == C.species.SPECIES_ENTEI, "RAIKOU and ENTEI roam")
  shot("released")
  if L.check(objectAt(10, 12) ~= nil, "EUSINE has come down") then
    L.goTo(10, 11)
    talk("eusine-tower", "down")
    L.check(objectAt(10, 12) == nil, "EUSINE left")
  end

  ---------------------------------------------------------------- the sightings
  L.restartScenario("route40") -- before CIANWOOD
  local function cianwood(tag)
    load("CianwoodCity", 11, 17)
    L.check(objectAt(10, 14) ~= nil, tag .. ": SUICUNE waits on the shore")
    shot(tag .. "-before")
    L.step("up")
    L.check(L.event(), tag .. ": the sighting starts")
  end
  local function sighting(tag, map, x, y, ox, oy)
    load(map, x, y)
    L.check(objectAt(ox, oy) ~= nil, tag .. ": SUICUNE waits there")
    shot(tag .. "-before")
    L.step("up")
    L.check(L.event(), tag .. ": the sighting starts (" .. L.where() .. ")")
    local frames = 0
    play(tag, { { "leaps", function()
      if objectAt(ox, oy) == nil then frames = frames + 1 end
      return frames > 6
    end } })
    L.check(objectAt(ox, oy) == nil, tag .. ": it bounded away")
  end
  cianwood("cianwood")
  heard = {}
  play("cianwood", nil, function() shot("eusine-battle") end)
  L.check(L.said(heard, "EUSINE"), "EUSINE speaks")
  L.check(flag("FLAG_HIDE_CIANWOOD_CITY_SUICUNE") and var("VAR_MAP_SCENE_CIANWOOD_CITY") == 1, "Cianwood: seen")
  L.check(flag("FLAG_HIDE_CIANWOOD_CITY_EUSINE"), "EUSINE left Cianwood")
  sighting("route42", "Route42", 24, 15, 26, 16)
  L.check(var("VAR_MAP_SCENE_ROUTE42") == 1, "Route 42: seen")
  sighting("route36", "Route36", 22, 8, 23, 6)
  L.check(var("VAR_MAP_SCENE_ROUTE42") == 0 and var("VAR_MAP_SCENE_CIANWOOD_CITY") == 2, "Route 36: the loop starts again")
  cianwood("cianwood-again")
  play("cianwood-again")
  L.check(var("VAR_MAP_SCENE_CIANWOOD_CITY") == 1 and not Battle.isActive(), "Cianwood again, without EUSINE")
  sighting("route42-again", "Route42", 24, 15, 26, 16)

  ---------------------------------------------------------------- the WISE TRIO
  L.restartScenario("tintower")
  load("EcruteakCity_WiseTriosRoom", 1, 4, "right")
  shot("trio-room")
  for _, sage in ipairs({ { "gaku", 4, 2 }, { "masa", 4, 6 }, { "koji", 6, 4 } }) do
    local direction = walkTo(sage[2], sage[3])
    if L.event() then play(sage[1]) elseif direction then talk(sage[1], direction) end
  end
  L.check(flag("FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER"), "KOJI lets the player pass")
  shot("trio-beaten")

  ---------------------------------------------------------------- TIN TOWER 1F
  local function enterTower(tag)
    load("EcruteakCity", 36, 7)
    L.step("up")
    L.wait(30)
    L.check(L.event(), tag .. ": the scene starts: " .. L.where())
  end
  heard = {}
  enterTower("tower")
  local shown = {}
  local st = meet("suicune", "SPECIES_SUICUNE", 50, {
    { "raikou-looks-in", function() return objectAt(7, 10) ~= nil end },
    { "entei-looks-in", function() return objectAt(12, 10) ~= nil end },
    { "suicune-comes", function() return objectAt(9, 10) ~= nil end },
  })
  if not st then return L.finish() end
  run()
  local said = play("suicune-ran")
  L.check(L.said(heard, "EUSINE") or L.said(said, "EUSINE"), "EUSINE comes in")
  L.check(not flag("FLAG_FOUGHT_SUICUNE") and var("VAR_MAP_SCENE_TIN_TOWER_1F") == 1, "run from: not fought")
  L.check(objectAt(9, 10) ~= nil, "run from: it waits at the dais's edge")
  shot("suicune-stays")
  load("TinTower_1F", 9, 14)
  L.wait(90)
  L.check(not L.event(), "walking in again: no second scene")
  local direction = walkTo(9, objectAt(9, 9) and 9 or 10)
  if direction then L.face(direction) end
  shot("suicune-again-before")
  L.tap("a")
  L.wait(12)
  st = meet("suicune-again", "SPECIES_SUICUNE", 50)
  if st then
    throwMasterBall()
    if L.event() then play("suicune-caught") end
    L.check(flag("FLAG_FOUGHT_SUICUNE"), "caught: fought")
    L.check(owned("SPECIES_SUICUNE") ~= nil, "SUICUNE is the player's")
    L.check(flag("FLAG_HIDE_CIANWOOD_CITY_SUICUNE") and var("VAR_MAP_SCENE_CIANWOOD_CITY") == 1
      and var("VAR_MAP_SCENE_ROUTE42") == 2, "the sightings end")
    L.check(not objectAt(9, 9) and not objectAt(9, 10), "it is gone from the floor")
    shot("caught-after")
  end
  load("TinTower_1F", 9, 14)
  L.check(not objectAt(9, 9) and not objectAt(9, 10), "and stays gone")
  L.check(objectAt(5, 9) ~= nil, "the sages have come to the tower")
  for i, sage in ipairs({ { 5, 10 }, { 11, 12 }, { 14, 7 } }) do
    local direction = walkTo(sage[1], sage[2] - 1)
    if direction then talk("tower-sage" .. i, direction) end
  end

  ---------------------------------------------------------------- knocked out instead
  L.restartScenario("tintower")
  ctx.setFlag("FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER", true)
  enterTower("knockout")
  st = meet("knockout", "SPECIES_SUICUNE", 50)
  if st then
    L.winBattle()
    play("knockout-after")
    L.check(flag("FLAG_FOUGHT_SUICUNE") and not objectAt(9, 9), "knocked out: gone for good")
    L.check(owned("SPECIES_SUICUNE") == nil, "and not the player's")
  end
  L.finish()
end
