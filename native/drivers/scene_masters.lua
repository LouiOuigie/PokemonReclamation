-- scene: masters (the Masters League up to the League's door)
-- Starts: scenario masters (in the player's house, MOM's welcome over), then played on: out of the
-- door (GOLD), up the Plateau's stairs (the summit), LANCE in the Center, a trainer on Route 3,
-- PEWTER's Gym (ROXANNE, then BROCK fought to the end), CELADON's (BRENDAN: lost, then won),
-- SAFFRON (MAY, TATE and LIZA, SABRINA) and GOLD at her Gym's door. Between towns the driver
-- travels by loading the map beside the next door.
-- Covers: every line of the scenes in order; each team (species, level, moves, item, IV, EV)
-- against game/src/data, and the prize money against the ROM hack's rule.
-- Shortened: every battle but BROCK's (foes at 1 HP); BROCK's is fought through with the
-- player's Pokemon kept standing. Not covered: the other five Leaders, FLANNERY, WATTSON,
-- WALLACE, rematches, the VS SEEKER, a loss to GOLD or MAY.
-- Run: tools/native.py run scene_masters    pictures: tools/native.py sheet .tbd/native/scene_masters
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_masters")
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local Battle = require("src.core.game3.battle")
  local Objects = require("src.core.game3.objects")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Pokemon = require("src.core.game3.pokemon")
  local Bag = require("src.core.game3.bag")
  if not L.startScenario("masters") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  local shots = 0
  local function shot(name) shots = shots + 1; L.shot(("%03d-%s.png"):format(shots, name)) end
  local function session() return L.session() end
  local function beaten(name) return Flags.isTrainerDefeated(Space.store, C.trainers[name]) end

  local source, checkTeam, pages = L.sourceTeam, L.checkTeam, L.sourcePages
  local heard = {}
  local function hear() for _, line in ipairs(L.lines()) do heard[#heard + 1] = line end end
  local function says(file, labels, tag)
    hear()
    local needles = {}
    for _, label in ipairs(labels) do for _, p in ipairs(pages(file, label)) do needles[#needles + 1] = p end end
    L.saidInOrder(heard, needles, tag)
    heard = {}
  end

  ---------------------------------------------------------------- helpers
  local function healParty()
    require("src.core.game3.party").healAll(session().party) -- HP, status and PP
  end
  local function load(map, x, y, facing)
    healParty()
    Map.load(nil, game, map, { x = x, y = y, facing = facing or "up" })
    L.wait(60)
    L.repel()
  end
  local function play(tag, stop, beats, midway, answer)
    local lines = L.playScene(shot, tag, stop, beats, midway, answer)
    for _, line in ipairs(lines) do heard[#heard + 1] = line end
  end
  local function toBattle(tag)
    healParty()
    play(tag, function() return Battle.isActive() end, nil, true)
    L.check(Battle.isActive(), tag .. ": the battle starts")
    local st, pic = L.trainerOpening()
    shot(tag .. "-opening")
    if not L.toCommand() then return L.check(false, tag .. ": no command menu") end
    shot(tag .. "-command")
    return true
  end
  local function win(tag)
    L.winBattle()
    hear()
  end
  local function after(tag, answer)
    play(tag, function() return not Battle.isActive() end, nil, false, answer or "b")
    L.settle()
    shot(tag .. "-end")
  end
  local function paid(before, prize, tag)
    L.check(session().money - before == prize, ("%s: the prize is ¥%d (got ¥%d)"):format(tag, prize, session().money - before))
  end
  ---------------------------------------------------------------- 1. GOLD's visit
  L.check(ctx.var("VAR_MASTERS_LEAGUE") == 0 and ctx.var("VAR_RECLAMATION_SCENE") == 7, "start: the Masters League not begun")
  L.check(session().map == "FR_PLAYERS_HOUSE_1F", "start: in the house (" .. L.where() .. ")")
  L.step("down")
  for _ = 1, 4 do if session().map ~= "FR_PALLET_TOWN" then L.step("down") end end
  play("gold-visit", function() return ctx.var("VAR_MASTERS_LEAGUE") == 1 end)
  L.check(session().map == "FR_PALLET_TOWN", "GOLD's visit is in PALLET TOWN")
  says("data/maps/PalletTown/scripts.inc", { "PalletTown_Text_GoldVisits" }, "GOLD's visit")
  L.settle()
  shot("gold-gone")

  ---------------------------------------------------------------- 2. the summit
  Flags.setTrainerDefeated(Space.store, C.trainers.TRAINER_YOUNGSTER_BEN, true)
  Flags.setTrainerDefeated(Space.store, C.trainers.TRAINER_CAMPER_LIAM, true)
  load("FR_INDIGO_PLATEAU_EXTERIOR", 11, 18, "up")
  for _ = 1, 8 do if L.event() then break end L.step("up") end
  L.check(L.event(), "the summit starts on the stairs")
  play("summit", function() return ctx.var("VAR_MASTERS_LEAGUE") == 2 end, {
    { "giovanni-walks", function() return Objects.at(11, 14) ~= nil or Objects.at(11, 15) ~= nil end },
    { "blue-leaves", function() return Objects.at(12, 14) ~= nil or Objects.at(12, 15) ~= nil end },
  })
  local F = "data/maps/IndigoPlateau_Exterior/scripts.inc"
  local order = {}
  for _, n in ipairs({ "GoldGreets", "LanceWelcome", "May", "Brendan", "Silver", "LanceLeaf", "Leaf", "LanceOneMissing",
    "MistyGiovanni", "Giovanni", "LanceConfession", "Brock", "Misty", "LanceMasters", "Blue", "LanceRules", "LeafSeat",
    "GoldRace" }) do order[#order + 1] = "IndigoPlateau_Exterior_Text_Summit" .. n end
  says(F, order, "the summit")
  L.settle()
  shot("summit-over")
  local left = 0
  for _, at in ipairs({ { 11, 8 }, { 9, 8 }, { 9, 9 }, { 9, 10 }, { 9, 11 }, { 13, 8 }, { 13, 9 }, { 13, 10 }, { 10, 11 },
    { 12, 11 }, { 10, 12 }, { 9, 12 }, { 15, 9 }, { 15, 10 } }) do if Objects.at(at[1], at[2]) then left = left + 1 end end
  L.check(left == 0, "everybody has gone (" .. left .. " left)")
  L.check(not beaten("TRAINER_YOUNGSTER_BEN") and not beaten("TRAINER_CAMPER_LIAM"), "Kanto's trainers count as unbeaten again")

  ---------------------------------------------------------------- 3. LANCE says who is left
  load("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 4, 8, "up")
  shot("center")
  L.tap("a")
  play("lance", function() return true end)
  hear()
  local all = table.concat(heard, " "):gsub("\n", " ")
  local named = {}
  for _, n in ipairs({ "BROCK", "MISTY", "LT. SURGE", "ERIKA", "KOGA", "SABRINA", "BLAINE" }) do
    if all:find(n, 1, true) then named[#named + 1] = n end
  end
  L.check(#named == 7 and not all:find("GIOVANNI", 1, true), "LANCE names the seven left, not GIOVANNI: " .. table.concat(named, " "))
  heard = {}

  ---------------------------------------------------------------- 4. an ordinary trainer
  load("FR_ROUTE_3", 18, 6, "left") -- COLTON watches up to x 15; BEN looks down column 17
  local money = session().money
  L.step("left")
  if toBattle("ben") then
    says("data/scripts/trainer_battle.inc", { "Text_KantoHasBeenTraining" }, "the first trainer explains")
    L.check(ctx.var("VAR_MASTERS_LEAGUE") == 3, "explained once (VAR_MASTERS_LEAGUE 3)")
    local prize = checkTeam("TRAINER_YOUNGSTER_BEN", { "SPECIES_RATICATE", "SPECIES_ARBOK" }, "Route 3")
    win("ben")
    after("ben-after")
    paid(money, prize, "BEN")
    L.check(beaten("TRAINER_YOUNGSTER_BEN"), "BEN is beaten")
  end

  ---------------------------------------------------------------- 5. ROXANNE, then BROCK
  load("FR_PEWTER_CITY", 15, 17, "up")
  L.step("up")
  L.settle()
  L.check(session().map == "FR_PEWTER_CITY_GYM", "into PEWTER's Gym by its door (" .. L.where() .. ")")
  shot("pewter-gym")
  Flags.setTrainerDefeated(Space.store, C.trainers.TRAINER_CAMPER_LIAM, true)
  money = session().money
  L.goTo(6, 6)
  if toBattle("roxanne") then
    local prize = checkTeam("TRAINER_LEADER_ROXANNE_MASTERS", nil, "PEWTER")
    win("roxanne")
    after("roxanne-after")
    paid(money, prize, "ROXANNE")
    L.check(beaten("TRAINER_LEADER_ROXANNE_MASTERS"), "ROXANNE is beaten")
    says("data/maps/PewterCity_Gym/text.inc", { "PewterCity_Gym_Text_RoxanneIntro" }, "ROXANNE's words")
  end

  L.goTo(6, 6)
  L.face("up")
  money = session().money
  -- the strongest water attack leads
  local water
  for i, mon in ipairs(session().party) do
    for _, mv in ipairs(mon.moves) do if (tonumber(type(mv) == "table" and mv.id or mv)) == ctx.move("SURF") then water = water or i end end
  end
  if water then session().party[1], session().party[water] = session().party[water], session().party[1] end
  L.tap("a")
  L.wait(10)
  if toBattle("brock") then
    local prize = checkTeam("TRAINER_LEADER_BROCK_MASTERS", nil, "PEWTER")
    local slot = 1
    for i, mv in ipairs(Battle.getState().player.mon.moves) do
      if (tonumber(type(mv) == "table" and mv.id or mv)) == ctx.move("SURF") then slot = i end
    end
    L.note("leading with " .. Pokemon.name(Battle.getState().player.mon.species) .. ", move " .. slot)
    local fainted, turns, lastFoe = {}, 0, nil
    for turn = 1, 150 do
      if not L.toCommand() then break end
      turns = turn
      local st = Battle.getState()
      if st.enemy.mon.species ~= lastFoe then
        lastFoe = st.enemy.mon.species
        shot("brock-vs-" .. tostring(Pokemon.name(lastFoe)):lower())
      end
      L.healPlayer()
      st.player.mon.pp[slot] = 15
      L.useMove(slot)
    end
    hear()
    L.note("BROCK fought to the end in " .. turns .. " turns")
    L.check(not Battle.isActive(), "BROCK's battle ended")
    L.check(L.said(heard, "FULL RESTORE"), "BROCK used a FULL RESTORE")
    play("brock-after", function() return Bag.has(session().bag, C.items.ITEM_TM37, 1) end)
    L.settle()
    shot("brock-after-end")
    paid(money, prize, "BROCK")
    L.check(beaten("TRAINER_LEADER_BROCK_MASTERS"), "BROCK is beaten")
    L.check(Bag.has(session().bag, C.items.ITEM_TM37, 1), "TM37 received")
    says("data/maps/PewterCity_Gym/text.inc", { "PewterCity_Gym_Text_BrockMastersDefeat", "PewterCity_Gym_Text_BrockMastersAfter" },
      "BROCK's words")
    L.check(ctx.var("VAR_MASTERS_RIVAL_PLACE") == 0, "one Leader: GOLD is nowhere yet")
  end

  ---------------------------------------------------------------- 6. BRENDAN, lost and then won
  local BRENDAN = ({ [0] = "BULBASAUR", "SQUIRTLE", "CHARMANDER" })[ctx.var("VAR_STARTER_MON")]
  BRENDAN = "TRAINER_BRENDAN_MASTERS_" .. BRENDAN
  local function celadon(tag)
    load("FR_CELADON_CITY", 11, 31, "up")
    L.step("up")
    for _ = 1, 4 do if L.event() then break end L.step("up") end
    L.check(session().map == "FR_CELADON_CITY_GYM", tag .. ": in CELADON's Gym")
  end
  celadon("brendan")
  money = session().money
  if toBattle("brendan-loss") then
    local prize = checkTeam(BRENDAN, nil, "CELADON")
    L.loseBattle()
    hear()
    -- the white screen's words, a button, then the nurse's script at the Center
    local Rush = require("src.ui.game3.whiteout_rush")
    for _ = 1, 3000 do
      if Rush.phase() == "wait" then break end
      if Battle.isActive() then L.tap("a"); L.wait(20) else L.wait(1) end
    end
    shot("brendan-loss-white")
    L.tap("a")
    L.wait(120)
    L.through(function()
      return not L.event() and not Rush.isActive() and session().map ~= "FR_CELADON_CITY_GYM"
    end, "a", 9000)
    L.settle()
    shot("brendan-loss-end")
    L.check(not beaten(BRENDAN), "after the loss BRENDAN is unbeaten")
    L.check(session().money < money, "the loss cost money")
    L.note("after the loss: " .. L.where())
  end
  heard = {}
  celadon("brendan again")
  money = session().money
  if toBattle("brendan") then
    local mons = source(BRENDAN)
    win("brendan")
    after("brendan-after")
    paid(money, 4 * mons[#mons].level * (select(2, source(BRENDAN))), "BRENDAN")
    L.check(beaten(BRENDAN), "BRENDAN is beaten")
    says("data/maps/CeladonCity_Gym/text.inc", { "CeladonCity_Gym_Text_BrendanWait", "CeladonCity_Gym_Text_BrendanIntro" },
      "BRENDAN's words")
    celadon("brendan after")
    L.settle()
    L.check(not Battle.isActive() and not L.event(), "beaten, he does not come again")
  end

  ---------------------------------------------------------------- 7. MAY, TATE and LIZA, SABRINA
  heard = {}
  local MAY = "TRAINER_MAY_MASTERS_" .. ({ [0] = "BULBASAUR", "SQUIRTLE", "CHARMANDER" })[ctx.var("VAR_STARTER_MON")]
  load("FR_SAFFRON_CITY", 46, 17, "up")
  money = session().money
  L.step("up")
  L.step("up")
  if toBattle("may") then
    local prize = checkTeam(MAY, nil, "SAFFRON")
    win("may")
    after("may-after")
    paid(money, prize, "MAY")
    L.check(beaten(MAY), "MAY is beaten")
    says("data/maps/SaffronCity/text.inc", { "SaffronCity_Text_MayIntro" }, "MAY's words")
  end

  load("FR_SAFFRON_CITY_GYM", 14, 13, "up")
  shot("saffron-gym")
  money = session().money
  L.step("up")
  if not L.event() then L.face("left"); L.tap("a"); L.wait(10) end
  if toBattle("tate-liza") then
    L.check(Battle.getState().double == true, "TATE and LIZA: a double battle")
    local prize = checkTeam("TRAINER_LEADER_TATE_LIZA_MASTERS", nil, "SAFFRON")
    local st = Battle.getState()
    for turn = 1, 60 do
      if not Battle.isActive() then break end
      if not L.toCommand() then break end
      st = Battle.getState()
      for _, mon in ipairs(st.playerParty or session().party) do mon.hp = 999 end
      for _, mon in ipairs(st.foeParty) do if mon.hp > 1 then mon.hp = 1 end end
      if turn == 2 then shot("tate-liza-turn2") end
      L.tap("a") -- FIGHT
      L.wait(16)
      L.tap("a") -- the first move
      L.wait(16)
      L.tap("a") -- its target, when one is asked
      L.wait(16)
    end
    hear()
    after("tate-liza-after")
    paid(money, prize, "TATE and LIZA")
    L.check(beaten("TRAINER_LEADER_TATE_LIZA_MASTERS"), "TATE and LIZA are beaten")
    says("data/maps/SaffronCity_Gym/text.inc", { "SaffronCity_Gym_Text_TateLizaIntro" }, "TATE and LIZA's words")
  end

  L.settle()
  L.goTo(14, 12)
  L.face("up")
  money = session().money
  L.tap("a")
  L.wait(10)
  if toBattle("sabrina") then
    local prize = checkTeam("TRAINER_LEADER_SABRINA_MASTERS", nil, "SAFFRON")
    win("sabrina")
    play("sabrina-after", function() return Bag.has(session().bag, C.items.ITEM_TM29, 1) end)
    L.settle()
    shot("sabrina-after-end")
    paid(money, prize, "SABRINA")
    L.check(beaten("TRAINER_LEADER_SABRINA_MASTERS"), "SABRINA is beaten")
    L.check(ctx.var("VAR_MASTERS_RIVAL_PLACE") ~= 0, "the second Leader fell: GOLD waits at this Gym")
  end

  ---------------------------------------------------------------- 8. GOLD at the Gym's door
  local GOLD = "TRAINER_GOLD_MASTERS_" .. ({ [0] = "TOTODILE", "CHIKORITA", "CYNDAQUIL" })[ctx.var("VAR_JOHTO_STARTER")]
  heard = {}
  load("FR_SAFFRON_CITY_GYM", 14, 22, "down")
  money = session().money
  L.step("down")
  for _ = 1, 3 do if session().map == "FR_SAFFRON_CITY_GYM" then L.step("down") end end
  L.check(session().map == "FR_SAFFRON_CITY", "out of the Gym's door (" .. L.where() .. ")")
  if toBattle("gold") then
    local prize = checkTeam(GOLD, nil, "SAFFRON")
    -- not L.winBattle: its one move is WATERFALL here, which POLITOED's WATER ABSORB drinks for ever
    for turn = 1, 80 do
      if not L.toCommand() then break end
      L.foeToOneHp()
      L.healPlayer()
      L.useMove(turn % 3 == 0 and 2 or 1)
    end
    hear()
    after("gold-after")
    paid(money, prize, "GOLD")
    L.check(beaten(GOLD), "GOLD is beaten")
    L.check(ctx.var("VAR_MASTERS_RIVAL_PLACE") == 0, "GOLD has gone")
    says("data/scripts/masters_league.inc", { "MastersLeague_Text_GoldIntro", "MastersLeague_Text_GoldReady",
      "MastersLeague_Text_GoldAfter" }, "GOLD's words")
  end
  L.finish()
end
