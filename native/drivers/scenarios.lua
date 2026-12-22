-- Every scenario start (native/mod/parts/scenarios.lua) against what
-- game/src/new_game.c sets: a new game, the start, then facts read from the
-- game (map and tile, party, a flag, a variable, money, a bag item, the heal
-- map) and one screenshot after the warp. The expected values below were written
-- from the C by hand, not from the mod's tables. One PASS/FAIL line per scenario.
--   all:    the 34 starts, the picker (START > SCENARIOS), then a `scenario.txt`
--           is left in the save folder
--   launch: the game starts by itself in that scenario, as DEBUG
-- Run: tools/native.py run scenarios      Look: tools/native.py sheet .tbd/native/scenarios
-- phases: all launch
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scenarios-" .. phase)
  local Bag = require("src.core.game3.bag")
  local Pokemon = require("src.core.game3.pokemon")
  local Player = require("src.core.game3.player")
  local Dex = require("src.core.game3.dex")
  local Storage = require("src.core.game3.storage")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Choice = require("src.ui.game3.choice")

  local function names(party)
    local out = {}
    for i, mon in ipairs(party) do
      out[i] = ((mon.nickname ~= "" and mon.nickname) or Pokemon.name(mon.species)) .. " " .. mon.level
    end
    return table.concat(out, ", ")
  end
  local function moves(mon, C)
    local out = {}
    for i, id in ipairs(mon.moves) do
      for moveName, value in pairs(C.moves) do if value == id and moveName:find("^MOVE_") then out[i] = moveName:gsub("^MOVE_", "") end end
    end
    return out
  end

  local KANTO = "BLAZE 74, LAPRAS 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66"
  local JOHTO_TEST = "TYPHLOSION 64, AMPHAROS 61, GYARADOS 60, PILOSWINE 59, SUDOWOODO 58, NOCTOWL 57"
  local function five(bonus)
    return ("TYPHLOSION %d, PIDGEOT %d, AMPHAROS %d, POLIWRATH %d, PILOSWINE %d"):format(49 + bonus, 47 + bonus, 47 + bonus, 46 + bonus, 46 + bonus)
  end
  local function johtoAt(level)
    return (JOHTO_TEST:gsub("%d+", tostring(level)))
  end
  local function pc(city) return "FR_" .. city .. "_POKEMON_CENTER_1F" end
  -- name, label, map, x, y, party, flag set, { var, value }, money, { item, count }, heal map, lockout, extra
  local EXPECT = {
    { "summons", "OAK'S SUMMONS", "FR_PALLET_TOWN", 6, 8, KANTO, "FLAG_SYS_GAME_CLEAR", { "VAR_MAP_SCENE_PALLET_TOWN_OAK", 4 }, 50000,
      { "POTION", 5 }, "FR_PLAYERS_HOUSE_1F", false },
    { "sendoff", "SEND-OFF", "FR_VERMILION_CITY", 24, 30, KANTO, "FLAG_RECEIVED_JOHTO_SUMMONS", { "VAR_MAP_SCENE_PALLET_TOWN_OAK", 3 }, 50000,
      { "ULTRA_BALL", 10 }, "FR_PLAYERS_HOUSE_1F", false },
    { "violetcity", "VIOLET CITY", "FR_VIOLET_CITY", 31, 31, "CYNDAQUIL 12, PIDGEY 9", "FLAG_HIDE_GOLD_AT_HOME",
      { "VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB", 5 }, 3000, { "POKE_BALL", 10 }, pc("VIOLET_CITY"), true },
    { "azaleatown", "AZALEA TOWN", "FR_AZALEA_TOWN", 18, 19, "QUILAVA 18, PIDGEOTTO 18, MAREEP 16", "FLAG_JOHTO_BADGE01_GET",
      { "VAR_MAP_SCENE_VIOLET_CITY", 3 }, 3000, { "SUPER_POTION", 5 }, pc("AZALEA_TOWN"), true, not_flag = "FLAG_JOHTO_BADGE02_GET" },
    { "ilexforest", "ILEX FOREST", "FR_AZALEA_TOWN", 6, 12, "QUILAVA 22, PIDGEOTTO 21, FLAAFFY 20", "FLAG_JOHTO_BADGE02_GET",
      { "VAR_MAP_SCENE_AZALEA_TOWN", 4 }, 3000, { "SUPER_POTION", 5 }, pc("AZALEA_TOWN"), true,
      trainer = "TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL", not_flag = "FLAG_JOHTO_BADGE03_GET" },
    { "route34", "ROUTE 34", "FR_ROUTE_34", 14, 41, "QUILAVA 22, PIDGEOTTO 21, FLAAFFY 20", "FLAG_GOT_BALL_FROM_KURT",
      { "VAR_MAP_SCENE_SLOWPOKE_WELL_B1F", 1 }, 3000, { "POKE_BALL", 10 }, pc("AZALEA_TOWN"), true,
      trainer = "TRAINER_LEADER_BUGSY", not_flag = "FLAG_JOHTO_BADGE03_GET" },
    { "route37", "ROUTE 37", "FR_ROUTE_37", 8, 16, "QUILAVA 27, PIDGEOTTO 26, FLAAFFY 25", "FLAG_FOUGHT_SUDOWOODO",
      { "VAR_MAP_SCENE_AZALEA_TOWN", 4 }, 3000, { "SQUIRTBOTTLE", 1 }, pc("GOLDENROD_CITY"), true,
      trainer = "TRAINER_LEADER_WHITNEY", not_flag = "FLAG_RELEASED_THE_BEASTS" },
    { "ecruteakgym", "ECRUTEAK GYM", "FR_ECRUTEAK_CITY", 7, 28, "QUILAVA 30, PIDGEOTTO 28, FLAAFFY 27", "FLAG_RELEASED_THE_BEASTS",
      { "VAR_JOHTO_STARTER", 0 }, 3000, { "SUPER_POTION", 10 }, pc("ECRUTEAK_CITY"), true,
      trainer = "TRAINER_SILVER_BURNED_TOWER_CHIKORITA", not_flag = "FLAG_JOHTO_BADGE04_GET" },
    { "route38", "ROUTE 38", "FR_ROUTE_38", 31, 8, "QUILAVA 33, PIDGEOTTO 31, FLAAFFY 30", "FLAG_JOHTO_BADGE04_GET",
      { "VAR_MAP_SCENE_CHERRYGROVE_CITY", 2 }, 3000, { "TM30", 1 }, pc("ECRUTEAK_CITY"), true, not_flag = "FLAG_GOT_HM03_FROM_DANCE_THEATER" },
    { "mtmortar", "MT.MORTAR", "FR_ROUTE_42", 10, 7, "QUILAVA 33, PIDGEOTTO 31, FLAAFFY 30", "FLAG_JOHTO_BADGE04_GET",
      { "VAR_MAP_SCENE_CHERRYGROVE_CITY", 2 }, 3000, { "TM30", 1 }, pc("ECRUTEAK_CITY"), true, not_flag = "FLAG_GOT_HM03_FROM_DANCE_THEATER" },
    { "route40", "ROUTE 40", "FR_OLIVINE_CITY", 1, 23, "QUILAVA 35, PIDGEOTTO 34, FLAAFFY 33, POLIWHIRL 32", "FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS",
      { "VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD", 1 }, 3000, { "SUPER_POTION", 15 }, pc("OLIVINE_CITY"), true,
      not_flag = "FLAG_JOHTO_BADGE05_GET", moves = { 4, "SURF,STRENGTH", 3 } },
    { "darkcave", "DARK CAVE", "FR_ROUTE_31", 36, 6, "QUILAVA 35, PIDGEOTTO 34, FLAAFFY 33, POLIWHIRL 32", "FLAG_GOT_HM03_FROM_DANCE_THEATER",
      { "VAR_MAP_SCENE_OLIVINE_CITY", 1 }, 3000, { "HM03", 1 }, pc("VIOLET_CITY"), true,
      not_flag = "FLAG_JOHTO_BADGE05_GET", moves = { 4, "ROCK_SMASH,SURF,STRENGTH", 2 } },
    { "olivinegym", "OLIVINE GYM", "FR_OLIVINE_CITY", 10, 12, "TYPHLOSION 40, PIDGEOT 38, AMPHAROS 38, POLIWHIRL 37", "FLAG_JOHTO_BADGE05_GET",
      { "VAR_MAP_SCENE_CIANWOOD_CITY", 1 }, 3000, { "HM02", 1 }, pc("OLIVINE_CITY"), true,
      trainer = "TRAINER_LEADER_CHUCK", not_flag = "FLAG_JOHTO_BADGE06_GET", moves = { 2, "FLY", 4 } },
    { "route42", "ROUTE 42", "FR_ECRUTEAK_CITY", 38, 26, "TYPHLOSION 44, PIDGEOT 42, AMPHAROS 42, POLIWRATH 41", "FLAG_JOHTO_BADGE06_GET",
      { "VAR_MAP_SCENE_OLIVINE_CITY", 1 }, 5000, { "ULTRA_BALL", 10 }, pc("OLIVINE_CITY"), true,
      not_flag = "FLAG_SAW_RED_GYARADOS", moves = { 1, "CUT", 4 } },
    { "mahogany", "MAHOGANY TOWN", "FR_MAHOGANY_TOWN", 11, 8, "TYPHLOSION 46, PIDGEOT 44, AMPHAROS 44, POLIWRATH 43", "FLAG_SAW_RED_GYARADOS",
      { "VAR_MAP_SCENE_MAHOGANY_MART", 1 }, 5000, { "RED_SCALE", 1 }, pc("OLIVINE_CITY"), true, not_flag = "FLAG_CLEARED_ROCKET_HIDEOUT" },
    { "mahoganygym", "PRYCE'S GYM", "FR_MAHOGANY_TOWN", 6, 14, "TYPHLOSION 46, PIDGEOT 44, AMPHAROS 44, POLIWRATH 43", "FLAG_CLEARED_ROCKET_HIDEOUT",
      { "VAR_MAP_SCENE_MAHOGANY_MART", 2 }, 5000, { "HM09", 1 }, pc("MAHOGANY_TOWN"), true, not_flag = "FLAG_JOHTO_BADGE07_GET" },
    { "radiotower", "RADIO TOWER", "FR_GOLDENROD_CITY", 5, 16, five(0), "FLAG_RADIO_TOWER_TAKEOVER",
      { "VAR_MAP_SCENE_MAHOGANY_TOWN", 2 }, 20000, { "TM13", 1 }, pc("GOLDENROD_CITY"), true,
      trainer = "TRAINER_LEADER_PRYCE", not_flag = "FLAG_CLEARED_RADIO_TOWER", not_item = "SILVER_WING", moves = { 4, "SURF,STRENGTH", 3 } },
    { "whirlislands", "WHIRL ISLANDS", "FR_CIANWOOD_CITY", 23, 44, five(0), "FLAG_JOHTO_BADGE07_GET",
      { "VAR_MAP_SCENE_MAHOGANY_TOWN", 2 }, 20000, { "SILVER_WING", 1 }, pc("CIANWOOD_CITY"), true,
      not_flag = "FLAG_CLEARED_RADIO_TOWER", not_item = "CLEAR_BELL", moves = { 4, "WHIRLPOOL,SURF,STRENGTH", 2 } },
    { "tintower", "TIN TOWER", "FR_ECRUTEAK_CITY", 18, 12, five(0), "FLAG_CLEARED_RADIO_TOWER",
      { "VAR_MAP_SCENE_RADIO_TOWER_5F", 2 }, 20000, { "CLEAR_BELL", 1 }, pc("ECRUTEAK_CITY"), true, not_item = "HM07" },
    { "icepath", "ICE PATH", "FR_MAHOGANY_TOWN", 18, 8, five(0), "FLAG_CLEARED_RADIO_TOWER",
      { "VAR_MAP_SCENE_RADIO_TOWER_5F", 2 }, 20000, { "SILVER_WING", 1 }, pc("MAHOGANY_TOWN"), true,
      not_item = "HM07", moves = { 5, "ROCK_SMASH", 4 } },
    { "blackthorn", "BLACKTHORN CITY", "FR_BLACKTHORN_CITY", 21, 30, five(4), "FLAG_JOHTO_BADGE07_GET",
      { "VAR_MAP_SCENE_RADIO_TOWER_5F", 2 }, 20000, { "HM07", 1 }, pc("BLACKTHORN_CITY"), true, not_flag = "FLAG_JOHTO_BADGE08_GET" },
    { "route45", "ROUTE 45", "FR_BLACKTHORN_CITY", 10, 33, five(4), "FLAG_JOHTO_BADGE08_GET",
      { "VAR_MAP_SCENE_DRAGON_SHRINE", 1 }, 20000, { "TM02", 1 }, pc("BLACKTHORN_CITY"), true, trainer = "TRAINER_LEADER_CLAIR" },
    { "route27", "ROUTE 27", "FR_NEW_BARK_TOWN", 19, 9, five(6), "FLAG_JOHTO_BADGE08_GET",
      { "VAR_MAP_SCENE_DRAGON_SHRINE", 1 }, 20000, { "TM02", 1 }, "FR_NEW_BARK_TOWN_ELMS_LAB", true,
      moves = { 4, "WATERFALL,WHIRLPOOL,SURF,STRENGTH", 1 }, friendship = 255 },
    { "victoryroad", "VICTORY RD", "FR_ROUTE_26", 7, 7, five(8), "FLAG_JOHTO_BADGE08_GET",
      { "VAR_MAP_SCENE_VICTORY_ROAD_GATE", 0 }, 20000, { "REVIVE", 3 }, "FR_NEW_BARK_TOWN_ELMS_LAB", true,
      not_flag = "FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO", friendship = 255 },
    { "league", "JOHTO LEAGUE", "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 4, 4, five(10), "FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO",
      { "VAR_MAP_SCENE_VICTORY_ROAD_JOHTO", 1 }, 20000, { "REVIVE", 8 }, "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", true,
      trainer = "TRAINER_GOLD_VICTORY_ROAD_TOTODILE" },
    { "reclamation", "RECLAMATION", "FR_TEAM_ROCKET_BASE_B3F", 10, 10, JOHTO_TEST, "FLAG_BEAT_JOHTO_LEAGUE",
      { "VAR_RECLAMATION_SCENE", 2 }, 3000, { "HM09", 1 }, pc("MAHOGANY_TOWN"), true, sealed = 3, shiny = 3,
      moves = { 3, "WATERFALL,ICE_BEAM,SURF,WHIRLPOOL", 1 } },
    { "magnettrain", "MAGNET TRAIN", "FR_GOLDENROD_CITY", 11, 16, JOHTO_TEST, "FLAG_HIDE_KANTO_BLOCKERS",
      { "VAR_KANTO_OPEN", 1 }, 50000, { "ORAN_BERRY", 3 }, pc("GOLDENROD_CITY"), false, shiny = 3, boxed = 9 },
    { "rainbowwing", "RAINBOW WING", "FR_OAKS_LAB", 6, 5, JOHTO_TEST, "FLAG_FOUGHT_SUICUNE",
      { "VAR_MAP_SCENE_TIN_TOWER_1F", 1 }, 50000, { "CLEAR_BELL", 1 }, "FR_PLAYERS_HOUSE_1F", false, shiny = 3, boxed = 9,
      not_flag = "FLAG_RECEIVED_RAINBOW_WING", not_item = "RAINBOW_WING" },
    { "hooh", "HO-OH", "FR_ECRUTEAK_CITY", 36, 7, JOHTO_TEST, "FLAG_RECEIVED_RAINBOW_WING",
      { "VAR_KANTO_OPEN", 1 }, 50000, { "RAINBOW_WING", 1 }, pc("ECRUTEAK_CITY"), false, shiny = 3, boxed = 9,
      not_flag = "FLAG_MET_ERIKA_IN_ILEX_FOREST" },
    { "celebi", "CELEBI", "FR_GOLDENROD_CITY", 15, 31, JOHTO_TEST, "FLAG_MET_ERIKA_IN_ILEX_FOREST",
      { "VAR_MAP_SCENE_AZALEA_TOWN", 4 }, 50000, { "ULTRA_BALL", 40 }, pc("GOLDENROD_CITY"), false, shiny = 3, boxed = 9,
      trainer = "TRAINER_LEADER_BUGSY" },
    { "masters", "MASTERS", "FR_PLAYERS_HOUSE_1F", 4, 7, JOHTO_TEST, "FLAG_RECEIVED_RAINBOW_WING",
      { "VAR_MASTERS_LEAGUE", 0 }, 50000, { "ULTRA_BALL", 40 }, "FR_PLAYERS_HOUSE_1F", false, shiny = 3, boxed = 9 },
    { "masterselite", "MASTERS ELITE4", "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 4, 6, johtoAt(85), "FLAG_RECEIVED_RAINBOW_WING",
      { "VAR_MASTERS_LEAGUE", 3 }, 50000, { "CLEAR_BELL", 1 }, "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", false, shiny = 3, boxed = 9,
      trainer = "TRAINER_LEADER_GIOVANNI_MASTERS" },
    { "mtsilver", "MT. SILVER", "FR_VICTORY_ROAD_GATE", 3, 6, johtoAt(95), "FLAG_RECEIVED_RAINBOW_WING",
      { "VAR_MASTERS_LEAGUE", 4 }, 50000, { "CLEAR_BELL", 1 }, "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", false, shiny = 3, boxed = 9,
      trainer = "TRAINER_LEADER_BROCK_MASTERS" },
    { "oak", "PROF. OAK", "FR_OAKS_LAB", 6, 4, johtoAt(95), "FLAG_RECEIVED_RAINBOW_WING",
      { "VAR_MASTERS_LEAGUE", 6 }, 50000, { "CLEAR_BELL", 1 }, "FR_PLAYERS_HOUSE_1F", false, shiny = 3, boxed = 9,
      trainer = "TRAINER_LEADER_MISTY_MASTERS" },
  }

  local function newGame()
    L.tbd().freshGame()
    for _ = 1, 4000 do if game.phase == "field" then break end L.wait(1) end
    L.wait(30)
  end

  -- The facts of one start; returns the list of those that are wrong.
  local function facts(row, tbd)
    local ctx, sess = tbd.ctx, L.session()
    local C = ctx.C
    local wrong = {}
    local function fact(ok, what) if not ok then wrong[#wrong + 1] = what end end
    local scenarioName, _, map, x, y, party, flag, var, money, item, heal, lockout = unpack(row, 1, 12)
    fact(sess.map == map and Player.cellX == x and Player.cellY == y,
      ("at %s %d,%d (wanted %s %d,%d)"):format(tostring(sess.map), Player.cellX, Player.cellY, map, x, y))
    fact(Player.facing == (scenarioName == "sendoff" and "right" or "up"), "facing " .. tostring(Player.facing))
    fact(names(sess.party) == party, "party " .. names(sess.party))
    fact(ctx.flag(flag), flag .. " not set")
    fact(ctx.var(var[1]) == var[2], var[1] .. " = " .. ctx.var(var[1]))
    fact(sess.money == money, "money " .. tostring(sess.money))
    fact(Bag.get(sess.bag, C.items["ITEM_" .. item[1]]) == item[2], item[1] .. " x" .. tostring(Bag.get(sess.bag, C.items["ITEM_" .. item[1]])))
    fact(sess.healMap == heal, "heal map " .. tostring(sess.healMap))
    fact(ctx.flag("FLAG_LOCKOUT_ACTIVE") == lockout and tbd.Theft.active(ctx.state()) == lockout, "Lockout " .. tostring(ctx.flag("FLAG_LOCKOUT_ACTIVE")))
    -- DebugSetUpKantoChampion, in every start
    fact(ctx.flag("FLAG_BADGE01_GET") and ctx.flag("FLAG_BADGE08_GET") and ctx.flag("FLAG_WORLD_MAP_SAFFRON_CITY")
      and ctx.flag("FLAG_SYS_POKEMON_GET") and ctx.flag("FLAG_SYS_NATIONAL_DEX") and not ctx.flag("FLAG_HIDE_SAFFRON_CIVILIANS"),
      "the Kanto Champion's flags")
    fact(Dex.isCaught(sess.dex, 80) and not Dex.isCaught(sess.dex, 81) and not Dex.isCaught(sess.dex, C.species.SPECIES_DRAGONITE),
      "the Pokedex is not numbers 1 to 80")
    if lockout then
      local stolen = ctx.state().stolen
      fact(names(stolen.party) == KANTO and stolen.party[1].evs.spe == 85 and stolen.party[1].ivs.hp == 31
        and stolen.money == 47000 and #stolen.sealed == (row.sealed or 0), "the Stolen Party and money")
    end
    for _, mon in ipairs(sess.party) do
      fact(mon.ivs.hp == 31 and mon.ivs.spe == 31 and mon.hp == mon.maxHp and mon.otId == sess.trainerId and #mon.moves >= 3
        and mon.evs.atk == ((party == KANTO or party:find("SUDOWOODO")) and 85 or 0), "IVs, EVs or moves of " .. mon.name)
    end
    if row.not_flag then fact(not ctx.flag(row.not_flag), row.not_flag .. " set too early") end
    if row.not_item then fact(not Bag.has(sess.bag, C.items["ITEM_" .. row.not_item], 1), row.not_item .. " given too early") end
    if row.trainer then fact(Flags.isTrainerDefeated(Space.store, C.trainers[row.trainer]), row.trainer .. " not beaten") end
    if row.moves then
      local mon = sess.party[row.moves[1]]
      local got, want = moves(mon, C), {}
      for move in row.moves[2]:gmatch("[^,]+") do want[#want + 1] = move end
      -- the moves the start sets, from the slot where the C puts the first of them
      fact(table.concat(got, ",", row.moves[3], math.min(#got, row.moves[3] + #want - 1)) == row.moves[2],
        mon.name .. "'s moves " .. table.concat(got, ","))
    end
    if row.friendship then fact(sess.party[1].friendship == row.friendship, "the lead's friendship " .. tostring(sess.party[1].friendship)) end
    if row.shiny then fact(Pokemon.isShiny(sess.party[row.shiny]) and not Pokemon.isShiny(sess.party[1]), "the RED GYARADOS is not the only shiny") end
    if row.boxed then fact(Storage.countTotalMons(sess.storage) == row.boxed, "PC holds " .. Storage.countTotalMons(sess.storage)) end
    return wrong
  end

  ------------------------------------------------------------------ launch
  if phase == "launch" then
    -- No button is pressed: the mod read scenario.txt and started the game itself.
    for _ = 1, 4000 do if game.phase == "field" and #L.session().party > 0 then break end L.wait(1) end
    L.wait(60)
    local tbd, sess = L.tbd(), L.session()
    L.check(game.phase == "field" and sess.name == "DEBUG", "the game started by itself, as DEBUG: " .. tostring(sess and sess.name))
    local wrong = facts(EXPECT[6], tbd)
    L.check(#wrong == 0, "scenario.txt: route34" .. (#wrong > 0 and ": " .. table.concat(wrong, "; ") or ""))
    L.check(love.filesystem.getInfo("scenario.txt") == nil, "scenario.txt was removed: the next new game is FireRed's")
    L.shot("90-launch-route34.png")
    return L.finish()
  end

  ------------------------------------------------------------------ all
  if not L.boot("new") then return L.finish() end
  local tbd = L.tbd()
  L.check(L.session().map == "FR_PLAYERS_HOUSE_2F" and #L.session().party == 0 and L.session().money == 3000
    and tbd.ctx.state().scenario == nil, "a new game without a scenario is FireRed's own")
  L.check(#tbd.scenarios == #EXPECT, #tbd.scenarios .. " scenarios listed")

  for i, row in ipairs(EXPECT) do
    if i > 1 then newGame() end
    local listed = tbd.scenarios[i]
    local ok, missing = pcall(tbd.scenario, row[1])
    local wrong = ok and facts(row, tbd) or { "error: " .. tostring(missing) }
    if not (listed and listed.name == row[1] and listed.label == row[2]) then
      wrong[#wrong + 1] = "listed as " .. tostring(listed and listed.name) .. " / " .. tostring(listed and listed.label)
    end
    L.check(#wrong == 0, ("scenario %-13s %s"):format(row[1], #wrong == 0
      and ("%s %d,%d; %s; ¥%d"):format(row[3], row[4], row[5], row[6], row[9]) or table.concat(wrong, "; ")))
    if ok and #missing > 0 then L.note(row[1] .. ": not ported: " .. table.concat(missing, ", ")) end
    L.wait(40) -- the map draws; a scene that starts by itself has begun
    L.shot(("%02d-%s.png"):format(i, row[1]))
    -- Leave whatever started (the Summons begins by itself) before the next new game.
    L.wait(10)
  end

  -- START > SCENARIOS: the entry is in the menu; the list picks a start.
  newGame()
  local Runtime = require("src.mods.Runtime")
  local items = Runtime.call("ui.start_menu.items", function(_, list) return list end, game, { { id = "exit", label = "EXIT" } })
  local entry
  for i, it in ipairs(items) do if it.label == "SCENARIOS" then entry = i end end
  L.check(entry and entry < #items and items[#items].id == "exit", "START has a SCENARIOS entry above EXIT")
  L.check(not tbd.ctx.flag("FLAG_BADGE01_GET") and not tbd.ctx.flag("FLAG_JOHTO_BADGE04_GET") and tbd.ctx.var("VAR_KANTO_OPEN") == 0
    and tbd.ctx.flag("FLAG_HIDE_OAK_IN_PALLET_TOWN"), "a new game from a running one keeps none of its flags")
  tbd.openScenarioPicker()
  L.wait(20)
  L.shot("80-picker-page1.png")
  L.check(Choice.isOpen(), "the list is open")
  for _ = 1, 6 do L.tap("down") L.wait(4) end
  L.tap("a") -- MORE
  L.wait(20)
  L.shot("81-picker-page2.png")
  L.tap("down") -- the second row of the second page: the 8th scenario, ECRUTEAK GYM
  L.wait(4)
  L.tap("a")
  for _ = 1, 4000 do if game.phase == "field" and #L.session().party > 0 then break end L.wait(1) end
  L.wait(40)
  local wrong = facts(EXPECT[8], tbd)
  L.check(#wrong == 0 and L.session().name == "LOUIE", "picked ECRUTEAK GYM from the list, still LOUIE" .. (#wrong > 0 and ": " .. table.concat(wrong, "; ") or ""))
  L.shot("82-picked-ecruteakgym.png")

  love.filesystem.write("scenario.txt", "route34\n")
  L.finish()
end
