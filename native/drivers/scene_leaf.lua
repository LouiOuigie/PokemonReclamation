-- scene: leaf (LEAF's two battles: MT. MOON from the summit on, then JOHTO's DARK CAVE)
-- Starts: scenario masters (the Masters League not begun); VAR_MASTERS_LEAGUE is then set as
-- the summit leaves it, and each cave is entered by loading the map a step from her.
-- Covers: not there before the summit; in DARK CAVE only after MT. MOON; her question, NO
-- costing nothing; YES, a loss (she waits), a win; every line in order; each team against
-- game/src/data; the prize; the MOON STONE and the NUGGET; gone for good afterwards.
-- Shortened: every battle (foes at 1 HP). Does not cover: a full bag, rematches.
-- Run: tools/native.py run scene_leaf    pictures: tools/native.py sheet .tbd/native/scene_leaf
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_leaf")
  local Map = require("src.core.game3.map")
  local Battle = require("src.core.game3.battle")
  local Objects = require("src.core.game3.objects")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Choice = require("src.ui.game3.choice")
  local Party = require("src.core.game3.party")
  local Bag = require("src.core.game3.bag")
  local Rush = require("src.ui.game3.whiteout_rush")
  if not L.startScenario("masters") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  local shots = 0
  local function shot(name) shots = shots + 1; L.shot(("%03d-%s.png"):format(shots, name)) end
  local function session() return L.session() end
  local function beaten(name) return Flags.isTrainerDefeated(Space.store, C.trainers[name]) end
  local function has(item) return Bag.has(session().bag, C.items[item], 1) end

  local heard = {}
  local function play(tag, stop, answer)
    for _, line in ipairs(L.playScene(shot, tag, stop, nil, true, answer)) do heard[#heard + 1] = line end
  end
  local function says(map, labels, tag)
    for _, line in ipairs(L.lines()) do heard[#heard + 1] = line end
    local needles = {}
    for _, label in ipairs(labels) do
      for _, p in ipairs(L.sourcePages("data/maps/" .. map .. "/text.inc", map .. "_Text_" .. label)) do
        needles[#needles + 1] = p
      end
    end
    L.saidInOrder(heard, needles, tag)
    heard = {}
  end
  local function load(map, x, y, facing)
    Party.healAll(session().party)
    Map.load(nil, game, map, { x = x, y = y, facing = facing or "up" })
    L.wait(60)
    L.repel()
  end
  -- Press A on her and read up to the question.
  local function ask(tag)
    L.tap("a")
    L.through(function() return Choice.isOpen() end, "a", 3000, true) -- not play: it answers choices
    for _, line in ipairs(L.lines()) do heard[#heard + 1] = line end
    L.wait(10)
    shot(tag .. "-question")
    return L.check(Choice.isOpen(), tag .. ": YES or NO")
  end

  -- name, map folder, map id, where she stands, trainer, gift
  local function meeting(at)
    local tag, x, y = at.tag, at.x, at.y
    load(at.id, x, y + 1, "up")
    shot(tag .. "-there")
    if not L.check(Objects.at(x, y) ~= nil, tag .. ": LEAF is at " .. x .. "," .. y) then return end

    heard = {}
    L.lines()
    local money = session().money
    if not ask(tag .. "-no") then return end
    L.tap("down")
    L.wait(10)
    L.tap("a")
    play(tag .. "-declined", function() return not L.event() end)
    L.settle()
    says(at.map, { "LeafChallenge", "LeafDeclined" }, tag .. ": NO, her words")
    L.check(not Battle.isActive() and Objects.at(x, y) ~= nil and session().money == money and not beaten(at.trainer),
      tag .. ": NO costs nothing and she stays")

    -- YES, and lose
    if not ask(tag .. "-loss") then return end
    L.tap("a")
    play(tag .. "-loss", function() return Battle.isActive() end)
    L.trainerOpening()
    if not L.check(L.toCommand(), tag .. ": the battle starts") then return end
    shot(tag .. "-opening")
    L.checkTeam(at.trainer, nil, tag)
    L.loseBattle()
    for _ = 1, 3000 do
      if Rush.phase() == "wait" then break end
      if Battle.isActive() then L.tap("a"); L.wait(20) else L.wait(1) end
    end
    shot(tag .. "-whiteout")
    L.tap("a")
    L.wait(120)
    L.through(function() return not L.event() and not Rush.isActive() and session().map ~= at.id end, "a", 9000)
    L.settle()
    L.check(not beaten(at.trainer), tag .. ": after a loss she is unbeaten")

    -- YES, and win
    load(at.id, x, y + 1, "up")
    L.check(Objects.at(x, y) ~= nil, tag .. ": she waits")
    heard = {}
    L.lines()
    money = session().money
    local had = has(at.gift)
    if not ask(tag .. "-yes") then return end
    L.tap("a")
    play(tag .. "-yes", function() return Battle.isActive() end)
    L.trainerOpening()
    if not L.check(L.toCommand(), tag .. ": the battle starts again") then return end
    shot(tag .. "-command")
    local prize = L.checkTeam(at.trainer, nil, tag)
    for turn = 1, 100 do
      if not L.toCommand(12000) then break end
      L.foeToOneHp()
      L.healPlayer()
      local mon = Battle.getState().player.mon
      local slot = (turn - 1) % 4 + 1
      if (mon.moves[slot] or 0) == 0 then slot = 1 end
      mon.pp[slot] = 10
      L.useMove(slot)
    end
    play(tag .. "-after", function() return not L.event() end)
    L.wait(30)
    L.settle()
    shot(tag .. "-gone")
    L.check(beaten(at.trainer), tag .. ": beaten")
    L.check(session().money - money == prize, ("%s: the prize is ¥%d (got ¥%d)"):format(tag, prize, session().money - money))
    L.check(not had and has(at.gift), tag .. ": " .. at.gift .. " received")
    says(at.map, { "LeafChallenge", "LeafAccepted", "LeafDefeat", "LeafAfter", "LeafGoodbye" }, tag .. ": her words")
    L.check(Objects.at(x, y) == nil, tag .. ": she has gone")
    load(at.id, x, y + 1, "up")
    L.check(Objects.at(x, y) == nil, tag .. ": and stays gone")
    shot(tag .. "-empty")
  end

  local moon = { tag = "mt-moon", map = "MtMoon_1F", id = "FR_MT_MOON_1F", x = 10, y = 35,
    trainer = "TRAINER_LEAF_MT_MOON", gift = "ITEM_MOON_STONE" }
  local cave = { tag = "dark-cave", map = "DarkCave_VioletEntrance", id = "FR_DARK_CAVE_VIOLET_ENTRANCE", x = 10, y = 2,
    trainer = "TRAINER_LEAF_DARK_CAVE", gift = "ITEM_NUGGET" }

  load(moon.id, moon.x, moon.y + 1, "up")
  shot("before-the-summit")
  L.check(Objects.at(moon.x, moon.y) == nil, "before the summit LEAF is not in MT. MOON")
  ctx.setVar("VAR_MASTERS_LEAGUE", 2)
  load(cave.id, cave.x, cave.y + 1, "up")
  L.check(Objects.at(cave.x, cave.y) == nil, "before MT. MOON she is not in DARK CAVE")
  meeting(moon)
  meeting(cave)
  L.finish()
end
