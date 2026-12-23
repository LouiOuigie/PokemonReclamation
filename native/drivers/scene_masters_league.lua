-- scene: masters-league (Kanto's League in the Masters League: LORELEI, BRUNO, AGATHA, LANCE,
-- GOLD as Champion with HO-OH last, the Hall of Fame, LANCE's word of BLUE)
-- Starts: scenario masterselite (all eight Leaders beaten, the team at level 85, beside the door's
-- attendant), then goes on by playing: every room is entered through its door.
--   league: the attendant's question, the four rooms, GOLD, the Hall of Fame, the Center.
--   resume: CONTINUE from the save the Hall of Fame made itself.
-- Checks: every line in order, each team against game/src/data, the prize, the doors, the
-- order of GOLD's Pokemon, no credits, VAR_MASTERS_LEAGUE 4, the flags reset.
-- Shortened: every battle (the player's Pokemon kept standing, the foes at 1 HP).
-- Does not cover: a loss, a second run, the Johto door (scene_league_door).
-- Run: tools/native.py run scene_masters_league    pictures: tools/native.py sheet .tbd/native/scene_masters_league
-- phases: league resume
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_masters_league-" .. phase)
  local Battle = require("src.core.game3.battle")
  local Transition = require("src.core.game3.battle_transition")
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Pokemon = require("src.core.game3.pokemon")
  local Party = require("src.core.game3.party")
  local Choice = require("src.ui.game3.choice")
  local HallOfFame = require("src.ui.game3.hall_of_fame")
  local Fade = require("src.ui.game3.fade")
  local shots = 0
  local prefix = phase == "resume" and 9 or 0
  local function shot(name) shots = shots + 1; L.shot(("%d%03d-%s.png"):format(prefix, shots, name)) end
  local function session() return L.session() end
  local CENTER = "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F"

  if phase == "resume" then
    if not L.boot("continue") then return L.finish() end
    L.tbd().DayNight.override = 12
    local ctx = L.tbd().ctx
    L.wait(60)
    shot("continued")
    L.check(session().map == "FR_INDIGO_PLATEAU_EXTERIOR" and Player.cellX == 11 and Player.cellY == 7,
      "CONTINUE after the Hall of Fame starts in front of the Plateau: " .. L.where())
    L.check(ctx.var("VAR_MASTERS_LEAGUE") == 4, "the save holds the Masters League won (VAR_MASTERS_LEAGUE 4)")
    return L.finish()
  end

  if not L.startScenario("masterselite") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  local ids = Transition.ids().ID
  local used
  local start = Transition.start
  function Transition.start(id, opts, done)
    used = { id = id, pic = opts and opts.mugshotPic }
    return start(id, opts, done)
  end

  local heard = {}
  local function hear() for _, line in ipairs(L.lines()) do heard[#heard + 1] = line end end
  local function says(map, labels, tag)
    hear()
    local needles = {}
    for _, label in ipairs(labels) do
      for _, p in ipairs(L.sourcePages("data/maps/" .. map .. "/text.inc", label)) do needles[#needles + 1] = p end
    end
    L.saidInOrder(heard, needles, tag)
  end
  local function play(tag, stop, answer)
    for _, line in ipairs(L.playScene(shot, tag, stop, nil, true, answer)) do heard[#heard + 1] = line end
  end

  -- The battle from the words before it to the field again. Returns the foes in the order
  -- they were sent out, and the prize.
  local function battle(tag, trainer)
    play(tag, function() return Transition.isActive() or Battle.isActive() end)
    if Transition.isActive() then
      L.wait(64)
      shot(tag .. "-transition")
      L.wait(48) -- the two portraits have slid in
      shot(tag .. "-portraits")
    end
    -- battle_setup.c: a Masters member or GOLD is not in its list, so BLUE's transition
    L.check(used and used.id == ids.BLUE, ("%s: BLUE's transition (%s, BLUE is %s)"):format(tag, tostring(used and used.id), tostring(ids.BLUE)))
    local st = L.trainerOpening()
    if not L.check(st ~= nil, tag .. ": the battle opens") then return nil end
    shot(tag .. "-opening")
    if not L.toCommand() then return nil end
    shot(tag .. "-command")
    local prize = L.checkTeam(trainer, nil, tag)
    local order, last = {}, nil
    local party = Battle.getState().foeParty
    order.ace = Pokemon.name(party[#party].species)
    for turn = 1, 100 do
      if not L.toCommand(12000) then break end
      st = Battle.getState()
      if st.enemy.mon.species ~= last then
        last = st.enemy.mon.species
        order[#order + 1] = Pokemon.name(last)
        shot(("%s-vs-%s"):format(tag, Pokemon.name(last):lower():gsub("[^%w]", "")))
      end
      L.foeToOneHp()
      L.healPlayer()
      -- no one move ends every team (WATER ABSORB, LEVITATE), so the slot changes each turn
      local slot = (turn - 1) % 4 + 1
      if (st.player.mon.moves[slot] or 0) == 0 then slot = 1 end
      st.player.mon.pp[slot] = 10
      L.useMove(slot)
    end
    hear()
    return order, prize
  end

  local function rest() Party.healAll(session().party) end

  ---------------------------------------------------------------- the door
  L.check(session().map == CENTER and ctx.var("VAR_MASTERS_LEAGUE") == 3, "start: in the Plateau's Center: " .. L.where())
  L.check(Objects.at(4, 7) == nil, "LANCE has left the lobby for his own room")
  shot("lobby")
  L.goTo(4, 3)
  L.step("up")
  L.through(function() return Choice.isOpen() end, "a", 3000, true) -- not play: it answers choices
  L.wait(10)
  shot("which-league")
  says("IndigoPlateau_PokemonCenter_1F", { "IndigoPlateau_PokemonCenter_1F_Text_KantoOpens",
    "IndigoPlateau_PokemonCenter_1F_Text_WhichEliteFour" }, "the attendant: Kanto's League has opened")
  L.tap("down")
  L.wait(10)
  L.tap("a")
  L.untilText("ELITE FOUR are waiting", "a", 600)
  shot("kanto-answer")
  L.through(function() return not L.busy() end, "a")
  L.goTo(4, 2)
  L.step("up")
  L.settle(300)
  if not L.check(session().map == "FR_POKEMON_LEAGUE_LORELEIS_ROOM", "the door leads to LORELEI: " .. L.where()) then
    return L.finish()
  end
  L.lines()

  ---------------------------------------------------------------- the Elite Four
  local ROOMS = {
    { key = "lorelei", map = "PokemonLeague_LoreleisRoom", id = "FR_POKEMON_LEAGUE_LORELEIS_ROOM",
      trainer = "TRAINER_ELITE_FOUR_LORELEI_MASTERS", y = 6, door = 2 },
    { key = "bruno", map = "PokemonLeague_BrunosRoom", id = "FR_POKEMON_LEAGUE_BRUNOS_ROOM",
      trainer = "TRAINER_ELITE_FOUR_BRUNO_MASTERS", y = 6, door = 2 },
    { key = "agatha", map = "PokemonLeague_AgathasRoom", id = "FR_POKEMON_LEAGUE_AGATHAS_ROOM",
      trainer = "TRAINER_ELITE_FOUR_AGATHA_MASTERS", y = 6, door = 2 },
    { key = "lance", map = "PokemonLeague_LancesRoom", id = "FR_POKEMON_LEAGUE_LANCES_ROOM",
      trainer = "TRAINER_ELITE_FOUR_LANCE_MASTERS", y = 9, door = 5 },
  }
  for _, row in ipairs(ROOMS) do
    L.settle(1500)
    hear()
    L.check(session().map == row.id, row.key .. ": in the room: " .. L.where())
    shot(row.key .. "-room")
    rest()
    heard = {}
    if not L.event() then
      L.goTo(6, row.y)
      L.face("up")
      L.tap("a")
    end
    local money = session().money
    local order, prize = battle(row.key, row.trainer)
    if not order then return L.finish() end
    play(row.key .. "-after", function() return not L.event() end)
    L.settle()
    shot(row.key .. "-door-open")
    L.check(session().money - money == prize, ("%s: the prize is ¥%d (got ¥%d)"):format(row.key, prize, session().money - money))
    says(row.map, { row.map .. "_Text_MastersIntro", row.map .. "_Text_MastersDefeat", row.map .. "_Text_MastersPostBattle" },
      row.key .. ": the words")
    L.lines()
    L.tap("a")
    L.through(function() return not L.busy() end, "a")
    local again = L.lines()
    local post = L.sourcePages("data/maps/" .. row.map .. "/text.inc", row.map .. "_Text_MastersPostBattle")
    L.check(L.said(again, post[1]) and not Battle.isActive(), row.key .. ": spoken to again, only the words after")
    L.goTo(6, row.door + 1)
    L.step("up")
    L.settle(300)
    if not L.check(session().map ~= row.id, row.key .. ": the door leads on: " .. L.where()) then return L.finish() end
  end

  ---------------------------------------------------------------- GOLD the Champion
  L.check(session().map == "FR_POKEMON_LEAGUE_CHAMPIONS_ROOM", "in the Champion's room: " .. L.where())
  rest()
  local money = session().money
  local order, prize = battle("gold", "TRAINER_CHAMPION_GOLD")
  if not order then return L.finish() end
  L.note("GOLD sent out: " .. table.concat(order, ", "))
  -- the send-out order after the first is the AI's (by matchup, and it may switch), as in the ROM
  L.check(order.ace == "HO-OH", "HO-OH is last in GOLD's party")
  L.check(L.said(heard, "CHAMPION GOLD would like to battle!"), "announced as CHAMPION GOLD")
  play("gold-after", function() return session().map == "FR_POKEMON_LEAGUE_HALL_OF_FAME" end)
  L.check(session().money - money == prize, ("GOLD: the prize is ¥%d (got ¥%d)"):format(prize, session().money - money))
  local M = "PokemonLeague_ChampionsRoom"
  local words = {}
  for _, n in ipairs({ "GoldIntro", "GoldDefeat", "GoldPostBattle" }) do words[#words + 1] = M .. "_Text_" .. n end
  for _, n in ipairs({ "LancePlayer", "LanceCongratulations", "LanceToGold", "GoldReply", "LanceComeWithMe" }) do
    words[#words + 1] = M .. "_Text_" .. n
  end
  says(M, words, "GOLD's room, word for word")

  ---------------------------------------------------------------- the Hall of Fame
  heard = {}
  play("hall", function() return HallOfFame.isOpen() end)
  says("PokemonLeague_HallOfFame", { "PokemonLeague_HallOfFame_Text_LanceCongratulations" }, "LANCE in the Hall of Fame")
  L.check(ctx.var("VAR_MASTERS_LEAGUE") == 4, "VAR_MASTERS_LEAGUE 4")
  local seen, last = 0, nil
  for f = 1, 12000 do
    if not HallOfFame.isOpen() then break end
    local ph = HallOfFame.phase and HallOfFame.phase()
    if ph ~= last and f > 30 and seen < 10 then
      last = ph
      L.wait(20)
      seen = seen + 1
      shot("hall-screen-" .. tostring(ph))
    end
    if f % 30 == 0 then L.tap("a") else L.wait(1) end
  end
  L.check(not HallOfFame.isOpen(), "the Hall of Fame screen ends")
  for _ = 1, 600 do if session().map == CENTER and not Fade.isActive() then break end L.wait(1) end
  L.check(session().map == CENTER, "no credits: the Plateau's Pokemon Center: " .. L.where())
  L.wait(60)
  shot("center-after")

  ---------------------------------------------------------------- LANCE's word of BLUE
  heard = {}
  if L.event() then play("lance-found", function() return not L.event() end) end
  L.settle()
  shot("lance-done")
  says("IndigoPlateau_PokemonCenter_1F", { "IndigoPlateau_PokemonCenter_1F_Text_LanceFoundRival" }, "LANCE says where BLUE is")
  L.check(ctx.flag("FLAG_LANCE_TOLD_OF_MT_SILVER"), "FLAG_LANCE_TOLD_OF_MT_SILVER")
  L.check(not ctx.flag("FLAG_DEFEATED_LORELEI") and not ctx.flag("FLAG_DEFEATED_BRUNO") and not ctx.flag("FLAG_DEFEATED_AGATHA")
    and not ctx.flag("FLAG_DEFEATED_LANCE") and not ctx.flag("FLAG_DEFEATED_CHAMP") and ctx.var("VAR_MAP_SCENE_POKEMON_LEAGUE") == 0
    and not Flags.isTrainerDefeated(Space.store, C.trainers.TRAINER_CHAMPION_GOLD), "the Elite Four and GOLD are reset")
  L.check(session().healMap == CENTER, "a white-out now leads to the Plateau: " .. tostring(session().healMap))
  L.finish()
end
