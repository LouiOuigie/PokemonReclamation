-- scene: mt-mortar (the KARATE KING's followers, HANK and his boulder, KIYO and TYROGUE)
-- Starts: scenario mtmortar (MORTY beaten, outside the left mouth on ROUTE 42).
-- In by the mouth; HANK before any follower is beaten and after one; the three followers in the
-- front caves (each sees the player); HANK's battle, the boulder pushed aside and still aside on a
-- later visit; the walk from there to KIYO over the ledges, battling whoever sees the player;
-- KIYO with a full team, then with room: TYROGUE at level 25; his words afterwards.
-- Does not cover: the walk between the front caves (the player is placed near each follower), the
-- upper floor and the basement's trainers, items, VS SEEKER rematches.
-- Cheats: trainers' HP set to 1 to win; the team is padded to six for the "no room" words.
-- Run: tools/native.py run scene_mt_mortar    pictures: tools/native.py sheet .tbd/native/scene_mt_mortar
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Battle = require("src.core.game3.battle")
  local Map = require("src.core.game3.map")
  local MapCatalog = require("src.import.gba.map_catalog")
  local Party = require("src.core.game3.party")
  local Message = require("src.ui.game3.message")
  local shots = 0
  local function shot(name) shots = shots + 1 L.shot(("%03d-%s.png"):format(shots, name)) end

  if not L.startScenario("mtmortar") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  local function flag(name) return ctx.flag(name) and true or false end
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local function beaten(name) return Flags.isTrainerDefeated(Space.store, C.trainers[name]) == true end
  local function on(map) return game.session.map == MapCatalog.pretToEngine(map) end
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
  -- beats are looked for in the first round, or after the battle when atBattle is given too
  local function play(tag, beats, atBattle)
    local all = {}
    local later = atBattle and beats
    if later then beats = nil end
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
        beats, later = later, nil
        for _, line in ipairs(L.lines()) do all[#all + 1] = line end
      end
    end
    return all
  end
  local function talk(tag, direction, beats, atBattle)
    L.face(direction)
    L.wait(10)
    L.tap("a")
    L.wait(12)
    if not L.check(L.event(), tag .. ": somebody answers (" .. L.where() .. ")") then return {} end
    return play(tag, beats, atBattle)
  end
  local function hank(tag, beats, atBattle)
    load("MtMortar_1F_Inside", 20, 44)
    return talk(tag, "up", beats, atBattle)
  end

  ---------------------------------------------------------------- in, and HANK's terms
  shot("route42")
  L.goTo(10, 6)
  L.step("up")
  L.wait(30)
  L.check(on("MtMortar_1F_Outside"), "into the left mouth: " .. L.where())
  shot("front-cave")
  local said = hank("hank-3")
  L.check(L.said(said, "3 of them still to go"), "HANK: three to go")
  L.check(objectAt(21, 43) ~= nil, "the boulder shuts the way")
  L.goTo(21, 44)
  if L.check(L.where():find("21,44") ~= nil, "beside the boulder: " .. L.where()) then
    said = talk("boulder", "up")
    L.check(L.said(said, "won't budge"), "the boulder's words")
  end

  ---------------------------------------------------------------- the followers
  local function follower(name, trainer, map, x, y, step)
    load(map, x, y, step)
    L.check(not beaten(trainer), name .. ": not yet beaten")
    L.step(step)
    for _ = 1, 3 do if L.event() then break end L.step(step) end
    if L.check(L.event(), name .. " sees the player (" .. L.where() .. ")") then
      play(name, nil, function() shot(name .. "-battle") end)
    end
    L.check(beaten(trainer), name .. ": beaten")
  end
  follower("daiki", "TRAINER_BLACK_BELT_DAIKI", "MtMortar_1F_Outside", 9, 16, "right")
  said = hank("hank-2")
  L.check(L.said(said, "2 of them still to go"), "HANK: two to go")
  follower("goro", "TRAINER_BLACK_BELT_GORO", "MtMortar_1F_Outside", 5, 25, "down")
  follower("mika", "TRAINER_CRUSH_GIRL_MIKA", "MtMortar_1F_Outside", 31, 12, "down")

  ---------------------------------------------------------------- HANK
  local pushed = 0
  said = hank("hank", { { "pushing", function()
    if objectAt(22, 43) then pushed = pushed + 1 end
    return pushed > 4
  end } }, function() shot("hank-battle") end)
  L.saidInOrder(said, { "You beat all three of them", "A deal's a deal", "The KARATE KING waits" }, "HANK")
  L.check(beaten("TRAINER_BLACK_BELT_HANK") and flag("FLAG_MOVED_MT_MORTAR_BOULDER"), "HANK beaten, the boulder moved")
  L.check(objectAt(23, 43) ~= nil and objectAt(21, 43) == nil, "the boulder is two cells along")
  L.check(objectAt(20, 43) ~= nil, "HANK has stepped back")
  shot("pushed")
  said = hank("hank-after")
  L.check(L.said(said, "going to sit down") and not Battle.isActive(), "HANK afterwards: no second battle")
  load("MtMortar_1F_Outside", 11, 22)
  load("MtMortar_1F_Inside", 20, 44)
  L.check(objectAt(23, 43) ~= nil and objectAt(21, 43) == nil, "a later visit: the boulder is still aside")

  ---------------------------------------------------------------- on to KIYO
  local fought = 0
  for _ = 1, 12 do
    local got = L.goTo(25, 26, true)
    if got == "there" then break end
    if got == "event" or L.event() then
      fought = fought + 1
      play("way-" .. fought)
    end
  end
  L.check(L.where():find("25,26") ~= nil, "walked from the boulder to KIYO: " .. L.where() .. ", " .. fought .. " met")
  shot("before-kiyo")
  while #L.session().party < 6 do
    assert(Party.giveMon(L.session(), C.species.SPECIES_RATTATA, 5))
  end
  said = talk("kiyo-full", "up", nil, function() shot("kiyo-battle") end)
  L.check(beaten("TRAINER_KARATE_KING_KIYO"), "KIYO beaten")
  L.check(not flag("FLAG_GOT_TYROGUE_FROM_KIYO") and #L.session().party == 6, "a full team: no TYROGUE yet")
  L.check(#said > 0, "and he says so")
  for _, line in ipairs(said) do L.note("kiyo: " .. line:gsub("\n", " / ")) end
  table.remove(L.session().party)
  local received = 0
  said = talk("kiyo-gift", "up", { { "received", function()
    if Message.isOpen() and tostring(Message.currentPage() or ""):find("received TYROGUE", 1, true) then received = received + 1 end
    return received > 40
  end } })
  L.check(not Battle.isActive() and L.said(said, "received TYROGUE"), "with room: TYROGUE is given, no second battle")
  local got = L.session().party[6]
  L.check(flag("FLAG_GOT_TYROGUE_FROM_KIYO") and got and got.species == C.species.SPECIES_TYROGUE and got.level == 25,
    "TYROGUE, level 25, joined: " .. tostring(got and got.level))
  said = talk("kiyo-after", "up")
  L.check(#said > 0 and #L.session().party == 6 and not L.said(said, "received"), "KIYO afterwards")
  shot("after")
  L.finish()
end
