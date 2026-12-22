-- The script functions ported from the newer C (parts/roamers, masters,
-- legends): each called by the ROM's own special number, then the ones with a
-- scene (Celebi, the puzzle, a Headbutt tree, LANCE, the Bug-Catching Contest)
-- played through the ROM's scripts by button presses. Expected values are from
-- the C, not from the mod.
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/native/drivers/lib.lua")(game, "new_specials")
  if not L.startScenario("route38") then return L.finish() end
  local ctx = L.tbd().ctx
  local Natives = require("src.core.game3.scripting.natives")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Map = require("src.core.game3.map")
  local Bag = require("src.core.game3.bag")
  local Dex = require("src.core.game3.dex")
  local Party = require("src.core.game3.party")
  local Player = require("src.core.game3.player")
  local Collision = require("src.core.game3.collision")
  local Encounters = require("src.core.game3.encounters")
  local Battle = require("src.core.game3.battle")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local BagMenu = require("src.ui.game3.bag_menu")
  local StartMenu = require("src.ui.game3.start_menu")
  local Roamer = require("src.core.game3.roamer")
  local MapCatalog = require("src.import.gba.map_catalog")
  local ModRuntime = require("src.mods.Runtime")
  local C = ctx.C
  local S = C.species

  local function sess() return L.session() end
  local script = { stringVars = {}, specialVars = {} }
  local adapters = { setStringVar = function(n, text) script.stringVars[n] = text end }
  local function var(name) return tonumber(Flags.getVar(Space.store, script, C.vars[name])) or 0 end
  local function call(name, vars)
    for k, v in pairs(vars or {}) do Flags.setVar(Space.store, script, C.vars[k], v) end
    local _, value, known = Natives.special(script, assert(C.specials[name], "no special " .. name), adapters)
    if not known then L.check(false, name .. " is registered") end
    return value
  end
  local function check(got, want, label) return L.check(got == want, ("%s: %s (wanted %s)"):format(label, tostring(got), tostring(want))) end
  local function warp(pret, x, y, facing)
    Map.load(nil, game, assert(MapCatalog.pretToEngine(pret), pret), { x = x, y = y, facing = facing or "up" })
    L.wait(60)
    L.settle()
  end
  local function idle() return not L.event() and not L.busy() end

  ---------------------------------------------------------------- badges (on ROUTE 38, four Johto badges)

  local function badge(move) return call("CheckBadgeForFieldMove", { VAR_0x8004 = C.moves["MOVE_" .. move] }) end
  check(badge("CUT"), 1, "Johto CUT with badge 2")
  check(badge("SURF"), 1, "Johto SURF with badge 4")
  check(badge("FLY"), 0, "Johto FLY without badge 5")
  check(badge("WATERFALL"), 0, "Johto WATERFALL without badge 8")
  check(badge("ROCK_SMASH"), 1, "Johto ROCK SMASH needs none")
  check(badge("DIG"), 1, "DIG needs none")
  check(require("src.core.game3.field_moves").hasBadge(Space.store, "FLY"), false, "the party menu's rule for FLY in Johto")

  local evo = require("src.core.game3.pokemon").evolutions(S.SPECIES_KADABRA)[1]
  L.check(evo and tonumber(evo.param or evo[2]) == 42, "the ROM's own evolutions: KADABRA at level 42, no trade")

  ---------------------------------------------------------------- items, eggs, KENYA, the Seer

  local lead = sess().party[1]
  lead.item, lead.heldItem = C.items.ITEM_ORAN_BERRY, C.items.ITEM_ORAN_BERRY
  check(call("PartyMonHoldsItem", { VAR_0x8004 = C.items.ITEM_ORAN_BERRY }), 1, "a held ORAN BERRY is found")
  check(call("PartyMonHoldsItem", { VAR_0x8004 = C.items.ITEM_NUGGET }), 0, "no NUGGET is held")

  ctx.setVar("VAR_JOHTO_STARTER", 0) -- CYNDAQUIL was picked
  ctx.setVar("VAR_STARTER_EGGS_GIVEN", 0)
  check(call("GetDueStarterEgg"), S.SPECIES_TOTODILE, "starter Egg 1")
  ctx.setVar("VAR_STARTER_EGGS_GIVEN", 1)
  check(call("GetDueStarterEgg"), S.SPECIES_CHIKORITA, "starter Egg 2")
  ctx.setVar("VAR_STARTER_EGGS_GIVEN", 2)
  check(call("GetDueStarterEgg"), 0, "Egg 3 waits for badge 6")

  local size = #sess().party
  call("GiveKenya")
  local kenya = sess().party[size + 1]
  L.check(var("VAR_RESULT") == 0 and kenya and kenya.species == S.SPECIES_SPEAROW and kenya.level == 18
    and kenya.nickname == "KENYA" and kenya.otName == "RANDY", "KENYA joins the party, RANDY's level 18 SPEAROW")
  call("TakeKenya")
  L.check(var("VAR_RESULT") == 2 and #sess().party == size, "TakeKenya takes it back")
  call("TakeKenya")
  check(var("VAR_RESULT"), 0, "no KENYA to take")

  lead.metLevel, lead.metLocation = lead.level - 12, 88 -- MAPSEC_PALLET_TOWN
  check(call("PokeSeer_ReadMon", { VAR_0x8004 = 0 }), 1, "the Seer: met by the player")
  L.check(var("VAR_0x8005") == 1 and script.stringVars[2] == "PALLET TOWN",
    ("the Seer: grown 12 levels, met at %s"):format(tostring(script.stringVars[2])))

  ---------------------------------------------------------------- the roaming beasts

  ctx.state().roamers = nil -- the scenario already let them loose, and they have moved since
  call("InitRoamer")
  local beasts = L.tbd().roamers()
  L.check(beasts and beasts[1].species == S.SPECIES_RAIKOU and beasts[2].species == S.SPECIES_ENTEI
    and beasts[1].level == 50 and beasts[1].map == MapCatalog.pretToEngine("Route42")
    and beasts[2].map == MapCatalog.pretToEngine("Route37"), "RAIKOU on ROUTE 42 and ENTEI on ROUTE 37, level 50")
  check(call("IsRoamerActive", { VAR_0x8004 = 1 }), 1, "ENTEI roams")
  local met
  for _ = 1, 400 do met = Roamer.tryEncounter(sess(), beasts[2].map) if met then break end end
  L.check(met and sess().roamer == beasts[2], "an encounter on its route is ENTEI")
  local before = beasts[1].map .. beasts[2].map
  Roamer.move(sess(), "warp", sess().map)
  L.check(beasts[1].map .. beasts[2].map ~= before, "they move when the player changes maps")
  check(call("HasCaughtLegendaryBeasts"), 0, "no beasts caught yet")
  for _, name in ipairs({ "SPECIES_RAIKOU", "SPECIES_ENTEI", "SPECIES_SUICUNE" }) do Dex.setCaught(sess().dex, S[name]) end
  check(call("HasCaughtLegendaryBeasts"), 1, "all three caught")

  ---------------------------------------------------------------- UNOWN

  ctx.setVar("VAR_UNOWN_CAUGHT_A_TO_P", 0x8001) -- A and P
  ctx.setVar("VAR_UNOWN_CAUGHT_Q_TO_Z", 0x200) -- Z
  check(call("CountCaughtUnown"), 3, "Unown letters counted")
  local function unown()
    return ModRuntime.call("encounter.species", function(e) return e end,
      { species = "UNOWN", speciesId = S.SPECIES_UNOWN, level = 5 }, { mapId = "FR_RUINS_OF_ALPH_INNER_CHAMBER" })
  end
  L.check(unown() == nil, "no Unown before a puzzle is solved")

  warp("RuinsOfAlph_KabutoChamber", 5, 4)
  L.tap("a")
  L.check(L.untilText("Put them in their places?"), "the puzzle asks")
  L.shot("01-puzzle.png")
  L.through(function() return ctx.flag("FLAG_SOLVED_KABUTO_PUZZLE") end, "a")
  L.check(ctx.flag("FLAG_SOLVED_KABUTO_PUZZLE"), "YES solves the KABUTO puzzle")
  local letters = true
  for _ = 1, 40 do
    local e = unown()
    local letter = e and require("src.core.game3.pokemon").unownLetter(e.personality)
    letters = letters and letter ~= nil and letter <= 10
  end
  L.check(letters, "after it, only letters A to K")

  ---------------------------------------------------------------- the Masters League

  local brock, misty = C.trainers.TRAINER_LEADER_BROCK_MASTERS, C.trainers.TRAINER_LEADER_MISTY_MASTERS
  local kanto -- some Kanto trainer the League powers up
  for id = 1, 800 do if L.tbd().kantoLevel(id) ~= 0 then kanto = id break end end
  Flags.setTrainerDefeated(Space.store, kanto, true)
  call("OpenMastersLeague")
  L.check(not Flags.isTrainerDefeated(Space.store, kanto) and var("VAR_MASTERS_LEAGUE") == 2,
    "OpenMastersLeague: Kanto trainer " .. tostring(kanto) .. " can be fought again")
  script.trainerBattleOpponentA = kanto
  check(call("TrainerShouldExplainMastersLeague"), 1, "that trainer explains it")
  Flags.setTrainerDefeated(Space.store, brock, true)
  Flags.setTrainerDefeated(Space.store, misty, true)
  check(call("CountBeatenMastersLeaders"), 2, "two Leaders beaten")
  check(call("BufferMastersLeadersLeft"), 5, "Leaders named as left (GIOVANNI comes last)")
  L.note("left: " .. tostring(script.stringVars[4]):gsub("\n", " / "))
  call("SetPlayerArrivalPos", { VAR_0x8004 = 5, VAR_0x8005 = 4 })
  L.check(Player.cellX == 5 and Player.cellY == 4, "SetPlayerArrivalPos moved the player")

  ctx.setVar("VAR_MASTERS_LEAGUE", 3)
  ctx.setFlag("FLAG_LOCKOUT_ACTIVE", false) -- route38 is inside the Lockout; the League is after it
  warp("IndigoPlateau_PokemonCenter_1F", 4, 6, "down")
  L.tap("a")
  local heard = L.untilText("SURGE")
  L.check(heard, "LANCE names the Leaders still to beat (msgbox gStringVar4)")
  L.shot("02-lance.png")
  L.through(idle, "b")

  ---------------------------------------------------------------- a Headbutt tree

  warp("Route34", 14, 41)
  local C_HEADBUTT = C.moves.MOVE_HEADBUTT
  local first = sess().party[1]
  if type(first.moves[1]) == "table" then first.moves[1].id = C_HEADBUTT else first.moves[1] = C_HEADBUTT end
  local function treeSpot()
    L.note("headbutt map " .. sess().map .. " " .. tostring(game.data.maps[sess().map] ~= nil))
    local layout = game.data.maps[sess().map].midLayout
    for y = 1, layout.height - 2 do
      for x = 1, layout.width - 2 do
        if Collision.canEnter(game, x, y, {}) then
          Player.reset(x, y, "up")
          for _, d in ipairs({ "up", "left", "right", "down" }) do
            Player.facing = d
            if L.tbd().facedTree() then return x, y, d end
          end
        end
      end
    end
  end
  local tx, ty, td = treeSpot()
  if L.check(tx ~= nil, "ROUTE 34 has a tree to headbutt") then
    warp("Route34", tx, ty, td)
    local faced = L.tbd().facedTree()
    L.note(("tree at %d,%d facing %s, faced=%s, script named=%s"):format(tx, ty, td, tostring(faced ~= nil),
      tostring(Space.vm and Space.vm.scripts and Space.vm.scripts.EventScript_HeadbuttTree ~= nil)))
    L.tap("a")
    L.wait(20)
    L.check(L.event(), "A on the tree starts EventScript_HeadbuttTree")
    L.shot("03-headbutt.png")
    L.through(function() return idle() or Battle.isActive() end, "b", 2000, true)
    local found
    for _ = 1, 60 do
      call("HeadbuttTreeEncounter")
      if var("VAR_RESULT") == 1 then found = Encounters._pendingWild break end
    end
    L.check(found and found.level == 18, "a level 18 Pokemon falls out of a ROUTE 34 tree")
    Encounters._pendingWild = nil
  end

  ---------------------------------------------------------------- CELEBI

  ctx.setVar("VAR_CELEBI_SCENE", 2) -- KURT has the GS BALL
  warp("AzaleaTown_KurtsHouse", 3, 5)
  check(ctx.var("VAR_CELEBI_SCENE"), 2, "KURT is still checking it in his house")
  warp("Route34", 14, 41)
  check(ctx.var("VAR_CELEBI_SCENE"), 3, "and is done once the player has left Azalea Town")

  ctx.setVar("VAR_CELEBI_SCENE", 6)
  warp("IlexForest", 10, 25)
  L.tap("a")
  local VirtualObjects = require("src.core.game3.virtual_objects")
  local flown = 0
  L.through(function()
    local rec = VirtualObjects.get and VirtualObjects.get(250)
    if rec then
      flown = flown + 1
      if flown == 120 then L.shot("04-celebi-flying.png") end
      if flown == 270 then L.shot("05-celebi-hovering.png") end
    end
    return Battle.isActive()
  end, "a", 6000, true)
  if L.check(Battle.isActive() and L.toCommand(), "CELEBI's battle begins") then
    local foe = L.battle().enemy.mon
    local moves = {}
    for i, m in ipairs(foe.moves or {}) do moves[i] = tonumber(type(m) == "table" and (m.id or m.move) or m) end
    L.check(foe.species == S.SPECIES_CELEBI and moves[1] == C.moves.MOVE_RECOVER and moves[4] == C.moves.MOVE_HEAL_BELL,
      "CELEBI, level " .. tostring(foe.level) .. ", knows RECOVER and HEAL BELL")
    L.shot("06-celebi-battle.png")
    L.winBattle() -- slot 1 is HEADBUTT since the tree
    L.through(function() return idle() and not Battle.isActive() end, "b")
  end

  ---------------------------------------------------------------- the Bug-Catching Contest

  L.restartScenario("route38")
  local mine = #sess().party
  warp("Route36_NationalParkGate", 8, 3)
  L.tap("a")
  L.through(function() return sess().map == MapCatalog.pretToEngine("NationalPark_BugContest") end, "a", 6000)
  L.settle()
  L.check(#sess().party == 1 and Bag.get(sess().bag, C.items.ITEM_SAFARI_BALL) == 20 and ctx.var("VAR_BUG_CONTEST") == 1,
    "registered: one Pokemon, 20 balls, in the park")
  call("BugContest_BufferMinutesLeft")
  check(script.stringVars[1], "20", "minutes left")
  L.shot("07-park.png")
  StartMenu.close()
  L.tap("start")
  L.wait(20)
  local ids = {}
  for _, e in ipairs(StartMenu.ENTRIES or {}) do ids[e.id] = true end
  L.check(ids.tbd_retire and not ids.save, "START has RETIRE instead of SAVE")
  L.shot("08-start-menu.png")
  L.tap("b")
  L.wait(20)

  -- a wild battle in the grass, then a ball thrown from the BAG
  require("src.core.game3.battle_bridge").startWild(nil, game, { species = S.SPECIES_CATERPIE, level = 7 })
  for _ = 1, 600 do if Battle.isActive() then break end L.wait(1) end
  local tries = 0
  while tries < 12 and L.toCommand() do
    tries = tries + 1
    L.foeToOneHp()
    L.tap("right") -- BAG
    L.wait(4)
    L.tap("a")
    for _ = 1, 200 do if BagMenu.isOpen() then break end L.wait(1) end
    L.wait(30)
    for _ = 1, 4 do if BagMenu.currentPocket() == "POKE_BALLS" then break end L.tap("right") L.wait(20) end
    L.tap("a")
    L.wait(20)
    L.tap("a")
    L.wait(60)
  end
  for _ = 1, 3 do
    L.through(function() return idle() and not Battle.isActive() end, "b", 6000)
    L.wait(30) -- the after-battle script starts once the field is free
  end
  L.check(#sess().party == 1 and ctx.state().contest and ctx.state().contest.caught
    and ctx.state().contest.caught.species == S.SPECIES_CATERPIE, "the catch is held for the contest, not in the party")

  L.tap("start")
  L.wait(20)
  local row
  for i, e in ipairs(StartMenu.ENTRIES or {}) do if e.id == "tbd_retire" then row = i end end
  for _ = 1, 12 do
    if StartMenu.cursor == row then break end
    L.tap(StartMenu.cursor < row and "down" or "up")
    L.wait(4)
  end
  L.tap("a")
  L.wait(20)
  local pictured
  L.throughPages(function() return pictured and ctx.var("VAR_BUG_CONTEST") == 0 and idle() end, "a", function(text)
    if not pictured and text:find("POINTS", 1, true) or text:find("point", 1, true) then
      pictured = true
      L.shot("09-results.png")
      local Objects = require("src.core.game3.objects")
      local shown = 0
      for _, id in ipairs(Objects._order) do
        local eo = Objects._byId[id]
        if eo and eo.visible and not eo.hidden and tonumber(eo.def.flag or eo.def.flagId or 0) >= C.flags.FLAG_TEMP_1
            and tonumber(eo.def.flag or eo.def.flagId) < C.flags.FLAG_TEMP_1 + 10 then shown = shown + 1 end
      end
      L.check(shown == 5, "five contestants wait for the results (" .. shown .. ")")
    end
    pictured = pictured or text:find("kept", 1, true) ~= nil
  end, 9000)
  local lines = L.lines()
  L.check(L.said(lines, "CATERPIE") and #sess().party == mine + 1 and sess().party[mine + 1].species == S.SPECIES_CATERPIE,
    "RETIRE: judged, the party returned with the CATERPIE after it")
  L.check(Bag.get(sess().bag, C.items.ITEM_SAFARI_BALL) == 0, "the contest's balls are gone")
  L.check(Bag.get(sess().bag, C.items.ITEM_ORAN_BERRY) + Bag.get(sess().bag, C.items.ITEM_SUN_STONE)
    + Bag.get(sess().bag, C.items.ITEM_EVERSTONE) + Bag.get(sess().bag, C.items.ITEM_SITRUS_BERRY) > 0, "a prize was given")
  L.shot("10-after.png")
  L.finish()
end
