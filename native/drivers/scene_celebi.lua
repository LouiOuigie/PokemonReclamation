-- scene: celebi (the GS BALL, KURT, the restless forest, CELEBI at the ILEX FOREST shrine)
-- Starts: scenario celebi (outside GOLDENROD's POKeMON CENTER, the credits rolled).
-- The attendant's GS BALL; KURT takes it, checks it until the player has left AZALEA, runs out with
-- it and gives it back; the gate on the way down; the shrine declined, then used: CELEBI run from
-- (quiet until the next visit), knocked out (gone), and, the flag cleared as a LEAGUE win clears
-- it, caught, with KURT coming to see; KURT's words afterwards. Each new visit to the forest is
-- made through the gate's door.
-- Does not cover: walking between the towns (the player is placed), the LEAGUE win itself, a
-- white-out into GOLDENROD's CENTER before the attendant has come.
-- Cheats: CELEBI's HP set to 1 to knock it out; MASTER BALL.
-- Run: tools/native.py run scene_celebi    pictures: tools/native.py sheet .tbd/native/scene_celebi
local root = os.getenv("TBD_ROOT")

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
  local Choice = require("src.ui.game3.choice")
  local shots = 0
  local function shot(name) shots = shots + 1 L.shot(("%03d-%s.png"):format(shots, name)) end

  if not L.startScenario("celebi") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  local function flag(name) return ctx.flag(name) and true or false end
  local function scene() return ctx.var("VAR_CELEBI_SCENE") end
  local function on(map) return game.session.map == MapCatalog.pretToEngine(map) end
  local function has() return Bag.get(L.session().bag, ctx.item("GS_BALL")) or 0 end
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
  local function play(tag, beats, answer)
    local said = L.playScene(shot, tag, function() return Battle.isActive() or not L.event() end, beats, true, answer)
    if not Battle.isActive() then L.settle() end
    return said
  end
  local function talk(tag, direction, beats, answer)
    L.face(direction)
    L.wait(10)
    L.tap("a")
    L.wait(12)
    if not L.check(L.event(), tag .. ": somebody answers (" .. L.where() .. ")") then return {} end
    return play(tag, beats, answer)
  end

  ---------------------------------------------------------------- the GS BALL
  L.check(scene() == 0 and has() == 0, "no GS BALL yet")
  L.step("up")
  L.wait(30)
  L.check(on("GoldenrodCity_PokemonCenter_1F"), "into the CENTER: " .. L.where())
  local said = play("attendant", { { "approaches", function() return Message.isOpen() and not Message.isTyping() end } })
  L.check(has() == 1 and scene() == 1, "the GS BALL is given")
  L.check(L.said(said, "GS BALL"), "she names it")

  ---------------------------------------------------------------- KURT
  local function toKurt()
    load("AzaleaTown", 8, 8)
    L.step("up")
    L.wait(30)
    L.check(on("AzaleaTown_KurtsHouse"), "into KURT's house: " .. L.where())
    L.goTo(3, 4)
  end
  toKurt()
  said = talk("kurt-takes", "up")
  -- the first talk may be his thanks for the SLOWPOKE and his ball
  if scene() == 1 then said = talk("kurt-takes-2", "up") end
  L.check(scene() == 2 and has() == 0, "KURT takes the GS BALL to check it")
  said = talk("kurt-checking", "up")
  L.check(scene() == 2 and #said > 0, "he is still checking while the player is in AZALEA")
  load("Route33", 10, 10)
  L.wait(10)
  L.check(scene() == 3, "out of AZALEA: the check is done (" .. scene() .. ")")
  toKurt()
  said = talk("kurt-runs", "up", { { "runs-out", function()
    local kurt = objectAt(3, 3)
    return scene() ~= 4 and not kurt and not Message.isOpen()
  end } })
  L.check(scene() == 4 and not objectAt(3, 3), "KURT ran out")
  shot("kurt-gone")
  L.goTo(4, 8)
  L.step("down")
  L.wait(30)
  L.check(on("AzaleaTown"), "out after him: " .. L.where())
  said = play("kurt-returns", { { "approaches", function() return Message.isOpen() and not Message.isTyping() end } })
  L.check(scene() == 5 and has() == 1, "KURT gives the GS BALL back: the forest is restless")

  ---------------------------------------------------------------- down to the forest
  load("Route34IlexForestGate", 4, 2, "down")
  shot("gate")
  local warned = {}
  for _ = 1, 12 do
    if on("IlexForest") then break end
    L.step("down")
    if L.event() then for _, line in ipairs(play("gate-warning")) do warned[#warned + 1] = line end end
  end
  L.check(#warned > 0, "the teacher in the gate warns")
  L.check(on("IlexForest"), "into the forest: " .. L.where())
  L.wait(40)
  local Weather = require("src.core.game3.weather")
  L.check(Weather.get() == Weather.SHADE, "the restless forest is dark")
  shot("forest-restless")
  -- from the gate's door, anew
  local function enterForest()
    load("Route34IlexForestGate", 4, 8, "down")
    L.step("down")
    L.step("down") -- onto the mat, then out
    L.wait(40)
    if L.event() then play("gate-again") end
    L.check(on("IlexForest"), "into the forest again: " .. L.where())
  end
  local function toShrine()
    L.repel()
    L.goTo(10, 25)
    if L.event() then play("on-the-way") L.goTo(10, 25) end
    L.face("up")
  end
  toShrine()
  L.check(objectAt(9, 25) ~= nil, "the LASS stands by the shrine")
  shot("shrine")
  said = talk("shrine-no", "up", nil, "b")
  L.check(L.said(said, "GS BALL would fit"), "the hole in the shrine")
  L.check(scene() == 5 and has() == 1 and not Battle.isActive(), "NO: nothing happens")

  local function arrives(tag)
    local all = L.playScene(shot, tag, function() return Battle.isActive() end, {
      { "flying", function() return Space_flying() end },
    }, true)
    if not L.check(L.toCommand(), tag .. ": the battle") then return false end
    local mon = Battle.getState().enemy.mon
    L.check(mon.species == C.species.SPECIES_CELEBI and mon.level == 70, tag .. ": CELEBI, level 70")
    local names = {}
    for i = 1, 4 do names[#names + 1] = mon.moves[i] end
    L.check(mon.moves[1] == ctx.move("RECOVER") and mon.moves[2] == ctx.move("ANCIENT_POWER")
      and mon.moves[3] == ctx.move("FUTURE_SIGHT") and mon.moves[4] == ctx.move("HEAL_BELL"),
      tag .. ": its four moves: " .. table.concat(names, ","))
    shot(tag .. "-battle")
    return true
  end
  local VirtualObjects = require("src.core.game3.virtual_objects")
  local frames = 0
  function Space_flying()
    if VirtualObjects.get(250) then frames = frames + 1 end
    return frames == 200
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
  end

  ---------------------------------------------------------------- run from
  L.face("up")
  L.wait(10)
  L.tap("a")
  L.wait(12)
  if not arrives("run") then return L.finish() end
  L.check(scene() == 6 and has() == 0, "the GS BALL is in the shrine")
  run()
  said = play("ran")
  L.check(L.said(said, "flew away"), "run from: it flies away")
  L.check(not flag("FLAG_CAUGHT_CELEBI") and not flag("FLAG_CELEBI_FLEW_AWAY"), "run from: neither flag")
  L.check(objectAt(9, 25) == nil, "the LASS has gone")
  L.check(Weather.get() == Weather.NONE, "after the battle it is light again")
  shot("ran-after")
  toShrine() -- the scene stepped the player back
  said = talk("shrine-quiet", "up")
  L.check(L.said(said, "perfectly still") and not Battle.isActive(), "this visit, the shrine is quiet")

  ---------------------------------------------------------------- knocked out
  enterForest()
  toShrine()
  frames = 0
  L.wait(10)
  L.tap("a")
  L.wait(12)
  if L.check(L.event(), "the next visit: the BALL shakes") and arrives("knockout") then
    L.winBattle()
    said = play("won")
    L.check(flag("FLAG_CELEBI_FLEW_AWAY") and not flag("FLAG_CAUGHT_CELEBI"), "knocked out: flew away")
  end
  enterForest()
  toShrine()
  said = talk("shrine-gone", "up")
  L.check(not Battle.isActive() and #said > 0, "knocked out: the shrine stays quiet")

  ---------------------------------------------------------------- caught
  ctx.setFlag("FLAG_CELEBI_FLEW_AWAY", false) -- what a LEAGUE win does
  local bag = L.session().bag
  for _, ball in ipairs({ "ULTRA_BALL", "GREAT_BALL", "POKE_BALL" }) do
    local n = Bag.get(bag, ctx.item(ball)) or 0
    if n > 0 then Bag.remove(bag, ctx.item(ball), n) end
  end
  Bag.add(bag, ctx.item("MASTER_BALL"), 1)
  enterForest()
  toShrine()
  frames = 0
  L.wait(10)
  L.tap("a")
  L.wait(12)
  if L.check(L.event(), "the flag cleared: it shakes again") and arrives("catch") then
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
    for f = 1, 6000 do
      if not Battle.isActive() then break end
      if f % 30 == 0 then L.tap("b") else L.wait(1) end
    end
    said = play("caught", { { "kurt-comes", function()
      return Message.isOpen() and not Message.isTyping() and (objectAt(9, 26) ~= nil)
    end } })
    L.check(flag("FLAG_CAUGHT_CELEBI"), "caught")
    local found
    for _, mon in ipairs(L.session().party) do if mon.species == C.species.SPECIES_CELEBI then found = mon end end
    for _, box in pairs(L.session().storage.boxes) do
      for _, mon in pairs(box.mons) do if mon.species == C.species.SPECIES_CELEBI then found = mon end end
    end
    L.check(found and found.level == 70, "CELEBI, level 70, is the player's")
    L.check(objectAt(9, 26) == nil and objectAt(2, 26) == nil, "KURT has gone again")
    shot("caught-after")
  end
  toKurt()
  said = talk("kurt-after", "up")
  L.check(#said > 0, "KURT speaks of it")
  for _, line in ipairs(said) do L.note("kurt after: " .. line:gsub("\n", " / ")) end
  L.finish()
end
