-- Scenario starts: the ROM hack's 34 debug starts (game/src/new_game.c,
-- DebugSetUp*; the picker in src/cheats.c; the names of tools/reclamation.py DEBUG_STARTS).
-- They are debug-build C, so the imported release ROM does not have them. Here
-- they are data, in the order the C runs them, and a small interpreter.
--   exports.scenarios           ordered { name, label } (the picker's labels)
--   exports.scenario(name)      puts a NEW game that is on the field into the start's state
--   exports.startScenario(name) starts a new game (same name and sprite) and applies it
--   exports.freshGame()         a new game from inside a running one (same name and sprite)
--   exports.openScenarioPicker  the list, also START > SCENARIOS
-- At launch: a file `scenario.txt` in the save folder holding a name starts that
-- scenario as DEBUG (the ROM's debug name), without the title screen, and is
-- removed. With no such file a new game is FireRed's own.
return function(mod, ctx)
  local Party = require("src.core.game3.party")
  local Pokemon = require("src.core.game3.pokemon")
  local Storage = require("src.core.game3.storage")
  local Bag = require("src.core.game3.bag")
  local Dex = require("src.core.game3.dex")
  local Options = require("src.core.game3.options")
  local HealLocations = require("src.core.game3.heal_locations")
  local MapCatalog = require("src.import.gba.map_catalog")
  local Map = require("src.core.game3.map")
  local Natives = require("src.core.game3.scripting.natives")
  local SummaryData = require("src.core.game3.summary_data")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local C = ctx.C
  local out = ctx.exports

  ---------------------------------------------------------------- the steps

  -- CreateMon(&mon, species, level, 31, hasFixedPersonality, personality, OT_ID_PLAYER_ID, 0):
  -- the player's own Pokemon with every IV 31 and the moves of its level.
  local function createMon(species, level, nickname, personality)
    local session = ctx.session()
    -- Party.giveMon also puts the Pokemon in the party and the Pokedex; the C does
    -- neither here, so it works on a stand-in for the save.
    local scratch = setmetatable({ party = {}, dex = { seen = {}, owned = {}, caught = {} } }, { __index = session })
    local ok, _, mon = Party.giveMon(scratch, C.species[species], level, nickname, { fixedPersonality = personality })
    assert(ok and mon, "could not create " .. species)
    mon.ivs = { hp = 31, atk = 31, def = 31, spe = 31, spa = 31, spd = 31 }
    return mon
  end
  -- SetMonMoveSlot.
  local function setMove(mon, slot, move)
    local id = C.moves[move]
    -- Every start gives a move to a Pokemon that already knows `slot - 1` moves.
    assert(slot <= #mon.moves + 1, "a gap in the moves of " .. mon.name)
    mon.moves[slot], mon.pp[slot], mon.maxPp[slot] = id, Pokemon.battleMove(id).pp, Pokemon.battleMove(id).pp
  end
  local function finish(mon)
    Pokemon.applyStats(mon)
    mon.hp = mon.maxHp
    return mon
  end
  -- GiveMonToPlayer: the party, or the PC when the party is full (never, in a start).
  local function giveToPlayer(mon)
    local party = ctx.session().party
    assert(#party < 6, "the party is full")
    party[#party + 1] = mon
  end

  local OPS = {}
  function OPS.flag(name) ctx.setFlag(name, true) end
  function OPS.clear(name) ctx.setFlag(name, false) end
  function OPS.flags(first, last) -- for (i = FIRST; i <= LAST; i++) FlagSet(i)
    for id = assert(C.flags[first], first), assert(C.flags[last], last) do ctx.setFlag(id, true) end
  end
  function OPS.var(name, value) ctx.setVar(name, value) end
  function OPS.trainer(name) -- SetTrainerFlag
    Flags.setTrainerDefeated(Space.store, assert(C.trainers[name], name), true)
  end
  function OPS.item(name, count) -- AddBagItem
    assert(Bag.add(ctx.session().bag, assert(C.items[name], name), count or 1), "no room for " .. name)
  end
  function OPS.items(first, last)
    for id = C.items[first], C.items[last] do assert(Bag.add(ctx.session().bag, id, 1)) end
  end
  function OPS.money(amount) ctx.session().money = amount end
  function OPS.option(key, value) Options.set(ctx.session(), key, value) end
  function OPS.dex(count) -- GetSetPokedexFlag(i, FLAG_SET_SEEN / FLAG_SET_CAUGHT), national numbers
    for i = 1, count do Dex.setCaught(ctx.session().dex, i) end
  end
  function OPS.nationalDex() -- EnableNationalPokedex
    Dex.enableNational(ctx.session())
    ctx.setFlag("FLAG_SYS_NATIONAL_DEX", true)
    ctx.setVar("VAR_NATIONAL_DEX", 0x6258)
  end
  -- DebugGiveMon: trained like a team that was played with (85 EVs in each stat),
  -- the four listed moves; a shiny one has the personality whose halves XOR to
  -- the trainer's ids.
  function OPS.sampleHistory() ctx.exports.history.sample(ctx.session().party) end
  function OPS.debugMon(species, level, moves, nickname, shiny)
    local session = ctx.session()
    local personality = shiny and bit.bxor(session.trainerId, Pokemon.playerSecretId(session)) or nil
    local mon = createMon(species, level, nickname, personality)
    mon.moves, mon.pp, mon.maxPp = {}, {}, {}
    for slot, move in ipairs(moves) do setMove(mon, slot, move) end
    mon.evs = { hp = 85, atk = 85, def = 85, spe = 85, spa = 85, spd = 85 }
    giveToPlayer(finish(mon))
  end
  -- CreateMon, SetMonMoveSlot for each { slot, move } (slots from 1), GiveMonToPlayer.
  function OPS.mon(species, level, moves, friendship)
    local mon = createMon(species, level)
    for _, pair in ipairs(moves or {}) do setMove(mon, pair[1], pair[2]) end
    if friendship then mon.friendship, mon.happiness = friendship, friendship end
    giveToPlayer(finish(mon))
  end
  function OPS.boxed(species, box, slot) -- gPokemonStoragePtr->boxes[box][slot], both from 0 in the C
    Storage.ensure(ctx.session()).boxes[box + 1].mons[slot + 1] = finish(createMon(species, 5))
  end
  function OPS.theft() out.theftTake() end
  function OPS.reclaim() out.theftReturn() end
  -- The Masters League starts: every party member to `level` by its experience
  -- (gExperienceTables), stats recalculated, the party healed.
  function OPS.levelParty(level)
    for _, mon in ipairs(ctx.session().party) do
      mon.level, mon.exp = level, SummaryData.expForLevel(mon.growthRate, level)
      finish(mon)
    end
    Party.healAll(ctx.session().party)
  end
  -- for (i = FIRST; i <= LAST; i++) SetTrainerFlag(i)
  function OPS.trainers(first, last)
    for id = assert(C.trainers[first], first), assert(C.trainers[last], last) do Flags.setTrainerDefeated(Space.store, id, true) end
  end
  -- A special of the ROM hack that another part of the mod ports (InitRoamer).
  local notPorted = {}
  function OPS.special(name)
    local special = Natives.MOD_SPECIALS[name]
    if special then special({}, nil) else notPorted[#notPorted + 1] = "special " .. name end
  end
  function OPS.heal(name) -- SetLastHealLocationWarp
    assert(HealLocations.applyToSession(ctx.session(), assert(C.heal_locations[name], name)), "no heal location " .. name)
  end
  -- SetWarpDestination + WarpIntoMap. CB2_NewGame faces the player east at the
  -- Send-off (towards OAK) and north everywhere else.
  function OPS.warp(map, x, y)
    local id = MapCatalog.pretToEngine(map)
    assert(ctx.game().data.maps[id], "no map " .. map)
    Map.load(nil, ctx.game(), id, { x = x, y = y, facing = map == "VermilionCity" and "right" or "up" })
  end

  local function run(steps)
    for _, step in ipairs(steps) do
      assert(OPS[step[1]], step[1])(unpack(step, 2))
    end
  end

  ---------------------------------------------------------------- DebugSetUpKantoChampion

  -- sDebugParty (ADR 0006): the party the Theft takes in every start. BLAZE's
  -- nickname shows that nicknames survive the Theft.
  local KANTO_CHAMPION = {
    { "flag", "FLAG_SYS_POKEMON_GET" }, { "flag", "FLAG_SYS_POKEDEX_GET" }, { "flag", "FLAG_SYS_B_DASH" },
    { "flag", "FLAG_SYS_GAME_CLEAR" }, { "flag", "FLAG_SYS_CAN_LINK_WITH_RS" }, { "flag", "FLAG_BEAT_ELITE_FOUR_REMATCH" },
    { "nationalDex" },
    { "flags", "FLAG_BADGE01_GET", "FLAG_BADGE08_GET" },
    { "flags", "FLAG_WORLD_MAP_PALLET_TOWN", "FLAG_WORLD_MAP_SAFFRON_CITY" },
    -- Saffron City once Silph Co is freed
    { "flag", "FLAG_HIDE_SAFFRON_ROCKETS" }, { "clear", "FLAG_HIDE_SAFFRON_CIVILIANS" },
    -- Pallet Town and Oak's lab after the National Dex scene
    { "var", "VAR_MAP_SCENE_PALLET_TOWN_OAK", 3 }, { "var", "VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB", 9 },
    { "clear", "FLAG_HIDE_OAK_IN_HIS_LAB" }, { "flag", "FLAG_HIDE_OAK_IN_PALLET_TOWN" }, { "flag", "FLAG_HIDE_RIVAL_IN_LAB" },
    { "flag", "FLAG_HIDE_BULBASAUR_BALL" }, { "flag", "FLAG_HIDE_SQUIRTLE_BALL" }, { "flag", "FLAG_HIDE_CHARMANDER_BALL" },
    { "flag", "FLAG_HIDE_POKEDEX" },
    { "dex", 80 }, -- DEBUG_OWNED_COUNT
    { "debugMon", "SPECIES_CHARIZARD", 74, { "MOVE_FLAMETHROWER", "MOVE_DRAGON_CLAW", "MOVE_EARTHQUAKE", "MOVE_AERIAL_ACE" }, "BLAZE" },
    { "debugMon", "SPECIES_LAPRAS", 70, { "MOVE_SURF", "MOVE_ICE_BEAM", "MOVE_THUNDERBOLT", "MOVE_CONFUSE_RAY" } },
    { "debugMon", "SPECIES_SNORLAX", 69, { "MOVE_BODY_SLAM", "MOVE_HYPER_BEAM", "MOVE_SHADOW_BALL", "MOVE_REST" } },
    { "debugMon", "SPECIES_JOLTEON", 68, { "MOVE_THUNDERBOLT", "MOVE_PIN_MISSILE", "MOVE_DOUBLE_KICK", "MOVE_QUICK_ATTACK" } },
    { "debugMon", "SPECIES_NIDOKING", 68, { "MOVE_MEGAHORN", "MOVE_ICE_BEAM", "MOVE_THUNDERBOLT", "MOVE_DOUBLE_KICK" } },
    { "debugMon", "SPECIES_DRAGONITE", 66, { "MOVE_OUTRAGE", "MOVE_FLY", "MOVE_ICE_BEAM", "MOVE_THUNDER_WAVE" } },
    { "sampleHistory" },
  }

  ---------------------------------------------------------------- DebugSetUpSummons

  -- Things for the Theft to take: items, money, and boxed Pokemon scattered
  -- across boxes so that compaction can be checked.
  local function summons(sendOff)
    local steps = { { "option", "textSpeed", 2 } } -- OPTIONS_TEXT_SPEED_FAST
    local function add(...) for _, step in ipairs({ ... }) do steps[#steps + 1] = step end end
    if sendOff then
      add({ "flag", "FLAG_RECEIVED_JOHTO_SUMMONS" }, { "clear", "FLAG_HIDE_VERMILION_CITY_PROF_OAK" },
        -- options that let a test get through the battle by pressing A only
        { "option", "battleStyle", 1 }, { "option", "battleScene", 1 })
    end
    add({ "item", "ITEM_POTION", 5 }, { "item", "ITEM_ULTRA_BALL", 10 }, { "item", "ITEM_BICYCLE", 1 },
      { "money", 50000 },
      { "boxed", "SPECIES_PIDGEY", 0, 4 }, { "boxed", "SPECIES_RATTATA", 2, 7 }, { "boxed", "SPECIES_ZUBAT", 5, 29 })
    if sendOff then
      add({ "warp", "VermilionCity", 24, 30 })
    else
      -- As when the game is continued after the rematch's credits: outside the
      -- player's house, OAK about to walk up.
      add({ "var", "VAR_MAP_SCENE_PALLET_TOWN_OAK", 4 }, { "warp", "PalletTown", 6, 8 })
    end
    return steps
  end

  ---------------------------------------------------------------- DebugSetUpReclamation

  -- As just before the Reclamation (ADR 0006): the test team stolen with a bag,
  -- money and boxed Pokemon to return, the Johto test team, eight Johto badges,
  -- the Johto League won and LANCE's lead heard. Every later start is the story
  -- finished instead (`scenario` from "magnettrain" on, in the C's enum order),
  -- with more on top; the C's last SetWarpDestination and heal location win.
  local LATE = { reclamation = 0, magnettrain = 1, rainbowwing = 2, hooh = 3, celebi = 4, masters = 5,
    masterselite = 6, mtsilver = 7, oak = 8 }
  local DONE -- DebugFinishAzaleaTown (defined with the Johto story below)
  local function reclamation(scenario)
    local at = assert(LATE[scenario])
    local steps = {
      { "flag", "FLAG_RECEIVED_JOHTO_SUMMONS" },
      { "item", "ITEM_POTION", 5 }, { "item", "ITEM_ULTRA_BALL", 10 }, { "item", "ITEM_ORAN_BERRY", 3 },
      { "item", "ITEM_TM26", 1 }, { "item", "ITEM_BICYCLE", 1 }, -- a key item: the Theft leaves it
      { "money", 50000 },
      { "boxed", "SPECIES_PIDGEY", 0, 0 }, { "boxed", "SPECIES_RATTATA", 0, 1 }, { "boxed", "SPECIES_ZUBAT", 0, 2 },
      { "theft" },
      { "debugMon", "SPECIES_TYPHLOSION", 64, { "MOVE_FLAMETHROWER", "MOVE_EARTHQUAKE", "MOVE_QUICK_ATTACK", "MOVE_CUT" } },
      { "debugMon", "SPECIES_AMPHAROS", 61, { "MOVE_THUNDERBOLT", "MOVE_FLASH", "MOVE_LIGHT_SCREEN", "MOVE_THUNDER_WAVE" } },
      { "debugMon", "SPECIES_GYARADOS", 60, { "MOVE_WATERFALL", "MOVE_ICE_BEAM", "MOVE_SURF", "MOVE_WHIRLPOOL" }, nil, true }, -- the RED GYARADOS
      { "debugMon", "SPECIES_PILOSWINE", 59, { "MOVE_EARTHQUAKE", "MOVE_ICE_BEAM", "MOVE_TAKE_DOWN", "MOVE_MIST" } },
      { "debugMon", "SPECIES_SUDOWOODO", 58, { "MOVE_ROCK_SLIDE", "MOVE_STRENGTH", "MOVE_LOW_KICK", "MOVE_ROCK_SMASH" } },
      { "debugMon", "SPECIES_NOCTOWL", 57, { "MOVE_PSYCHIC", "MOVE_HYPNOSIS", "MOVE_FLY", "MOVE_AERIAL_ACE" } },
      { "flag", "FLAG_SYS_POKEMON_GET" },
      { "item", "ITEM_HYPER_POTION", 10 }, { "item", "ITEM_FULL_RESTORE", 5 }, { "item", "ITEM_REVIVE", 5 },
      { "flags", "FLAG_JOHTO_BADGE01_GET", "FLAG_JOHTO_BADGE08_GET" },
      -- these late checkpoints are for testing the whole Johto map
      { "items", "ITEM_HM01", "ITEM_HM09" },
      { "flags", "FLAG_WORLD_MAP_NEW_BARK_TOWN", "FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO" },
      { "heal", "HEAL_LOCATION_MAHOGANY_TOWN" },
      { "flag", "FLAG_BEAT_JOHTO_LEAGUE" }, { "var", "VAR_RECLAMATION_SCENE", 2 },
      { "flag", "FLAG_UNCOVERED_MAHOGANY_MART_STAIRS" }, { "var", "VAR_MAP_SCENE_MAHOGANY_MART", 2 },
      { "flag", "FLAG_HIDE_MAHOGANY_MART_LANCE" },
      { "var", "VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F", 3 }, { "var", "VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F", 3 },
      { "flag", "FLAG_CLEARED_ROCKET_HIDEOUT" },
      { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B2F_LANCE" }, { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B2F_DRAGONITE" },
      { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B2F_EXECUTIVE" }, { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B3F_EXECUTIVE" },
      { "flag", "FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE" }, { "flag", "FLAG_OPENED_DOOR_TO_ROCKET_HIDEOUT_TRANSMITTER" },
    }
    if scenario == "reclamation" then
      -- Max waits in GIOVANNI's office in the hideout; the player stands below its door.
      steps[#steps + 1] = { "warp", "TeamRocketBase_B3F", 10, 10 }
      return steps
    end
    local function add(...) for _, step in ipairs({ ... }) do steps[#steps + 1] = step end end
    -- The Reclamation won, home by DRAGONITE, the credits rolled, MOM seen:
    -- outside GOLDENROD's station.
    add({ "reclaim" },
      { "flag", "FLAG_HIDE_KANTO_BLOCKERS" }, { "var", "VAR_KANTO_OPEN", 1 }, { "var", "VAR_RECLAMATION_SCENE", 7 })
    local heal, warp = "GOLDENROD_CITY", { "warp", "GoldenrodCity", 11, 16 }
    if scenario == "rainbowwing" then
      add({ "var", "VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB", 9 }, { "clear", "FLAG_HIDE_OAK_IN_HIS_LAB" })
      heal, warp = "PALLET_TOWN", { "warp", "PalletTown_ProfessorOaksLab", 6, 5 }
    end
    if at >= LATE.rainbowwing then
      add({ "item", "ITEM_CLEAR_BELL", 1 }, { "item", "ITEM_ULTRA_BALL", 30 },
        { "flag", "FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER" }, { "flag", "FLAG_FOUGHT_SUICUNE" },
        { "var", "VAR_MAP_SCENE_TIN_TOWER_1F", 1 })
    end
    if at >= LATE.hooh then
      add({ "item", "ITEM_RAINBOW_WING", 1 }, { "flag", "FLAG_RECEIVED_RAINBOW_WING" })
      heal, warp = "ECRUTEAK_CITY", { "warp", "EcruteakCity", 36, 7 }
    end
    if scenario == "celebi" then
      add(unpack(DONE))
      add({ "flag", "FLAG_HERDED_FARFETCHD" }, { "flag", "FLAG_GOT_HM01_FROM_CHARCOAL_MASTER" },
        { "flag", "FLAG_MET_ERIKA_IN_ILEX_FOREST" })
      heal, warp = "GOLDENROD_CITY", { "warp", "GoldenrodCity", 15, 31 }
    end
    if scenario == "masters" then
      heal, warp = "PALLET_TOWN", { "warp", "PalletTown_PlayersHouse_1F", 4, 7 }
    end
    if at >= LATE.masterselite then
      -- All eight Leaders beaten, the team at level 85 (95 from MT. SILVER on), beside the attendant.
      add({ "trainers", "TRAINER_LEADER_BROCK_MASTERS", "TRAINER_LEADER_GIOVANNI_MASTERS" },
        { "levelParty", at >= LATE.mtsilver and 95 or 85 }, { "var", "VAR_MASTERS_LEAGUE", 3 })
      heal, warp = "INDIGO_PLATEAU", { "warp", "IndigoPlateau_PokemonCenter_1F", 4, 6 }
    end
    if scenario == "mtsilver" then
      -- GOLD beaten as CHAMPION, in the League's gate by the door to MT. SILVER
      add({ "var", "VAR_MASTERS_LEAGUE", 4 }, { "var", "VAR_MAP_SCENE_VICTORY_ROAD_GATE", 1 })
      warp = { "warp", "VictoryRoadGate", 3, 6 }
    end
    if scenario == "oak" then
      -- POKeMON MASTER, in front of OAK
      add({ "var", "VAR_MASTERS_LEAGUE", 6 }, { "var", "VAR_MAP_SCENE_MT_SILVER", 4 },
        { "var", "VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB", 9 }, { "clear", "FLAG_HIDE_OAK_IN_HIS_LAB" })
      heal, warp = "PALLET_TOWN", { "warp", "PalletTown_ProfessorOaksLab", 6, 4 }
    end
    add({ "heal", "HEAL_LOCATION_" .. heal }, warp)
    return steps
  end

  ---------------------------------------------------------------- DebugSetUpVioletCity

  -- As after Silver's theft was reported: Cyndaquil chosen, Gold has Totodile,
  -- Silver has Chikorita, the egg is with Elm.
  local VIOLET_CITY = {
    { "money", 50000 }, { "flag", "FLAG_RECEIVED_JOHTO_SUMMONS" }, { "theft" },
    { "mon", "SPECIES_CYNDAQUIL", 12 }, { "mon", "SPECIES_PIDGEY", 9 },
    { "flag", "FLAG_SYS_POKEMON_GET" },
    { "item", "ITEM_POKE_BALL", 10 }, { "item", "ITEM_POTION", 5 },
    { "var", "VAR_JOHTO_STARTER", 0 },
    { "flag", "FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL" }, { "flag", "FLAG_HIDE_ELMS_LAB_TOTODILE_BALL" },
    { "flag", "FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL" }, { "flag", "FLAG_HIDE_GOLD_AT_HOME" },
    { "flag", "FLAG_HIDE_NEW_BARK_TOWN_SILVER" },
    { "var", "VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB", 5 }, { "var", "VAR_MAP_SCENE_CHERRYGROVE_CITY", 2 },
    { "heal", "HEAL_LOCATION_VIOLET_CITY" },
    { "warp", "VioletCity", 31, 31 },
  }

  ---------------------------------------------------------------- the Johto starts

  -- enum DebugJohtoStart, in story order, with sStarts: map, x, y, heal location.
  local JOHTO = {
    { "azaleatown", "AzaleaTown", 18, 19, "AZALEA_TOWN" },
    { "ilexforest", "AzaleaTown", 6, 12, "AZALEA_TOWN" },
    { "route34", "Route34", 14, 41, "AZALEA_TOWN" },
    { "route37", "Route37", 8, 16, "GOLDENROD_CITY" },
    { "ecruteakgym", "EcruteakCity", 7, 28, "ECRUTEAK_CITY" },
    { "route38", "Route38", 31, 8, "ECRUTEAK_CITY" },
    { "mtmortar", "Route42", 10, 7, "ECRUTEAK_CITY" },
    { "route40", "OlivineCity", 1, 23, "OLIVINE_CITY" },
    { "darkcave", "Route31", 36, 6, "VIOLET_CITY" },
    { "olivinegym", "OlivineCity", 10, 12, "OLIVINE_CITY" },
    { "route42", "EcruteakCity", 38, 26, "OLIVINE_CITY" },
    { "mahogany", "MahoganyTown", 11, 8, "OLIVINE_CITY" },
    { "mahoganygym", "MahoganyTown", 6, 14, "MAHOGANY_TOWN" },
    { "radiotower", "GoldenrodCity", 5, 16, "GOLDENROD_CITY" },
    { "whirlislands", "CianwoodCity", 23, 44, "CIANWOOD_CITY" },
    { "tintower", "EcruteakCity", 18, 12, "ECRUTEAK_CITY" },
    { "icepath", "MahoganyTown", 18, 8, "MAHOGANY_TOWN" },
    { "blackthorn", "BlackthornCity", 21, 30, "BLACKTHORN_CITY" },
    { "route45", "BlackthornCity", 10, 33, "BLACKTHORN_CITY" },
    { "route27", "NewBarkTown", 19, 9, "NEW_BARK_TOWN" },
    { "victoryroad", "Route26", 7, 7, "NEW_BARK_TOWN" },
    { "league", "IndigoPlateau_PokemonCenter_1F", 4, 4, "INDIGO_PLATEAU" },
  }
  local ORDER = {} -- name -> place in story order
  for i, row in ipairs(JOHTO) do ORDER[row[1]] = i end
  local function from(start, name) return ORDER[start] >= ORDER[name] end

  -- DebugSetUpJohtoParty. HM02 is Chuck's wife's, so PIDGEOT flies from Olivine's Gym on.
  local function johtoParty(start)
    if from(start, "radiotower") then
      -- As after Pryce: about the Radio Tower's Rockets, its executives and Silver.
      -- TYPHLOSION cuts, POLIWRATH surfs. Blackthorn's team is four levels higher,
      -- Route 27's six, Victory Road's eight, the League's ten.
      local bonus = from(start, "league") and 10 or from(start, "victoryroad") and 8 or from(start, "route27") and 6
        or from(start, "blackthorn") and 4 or 0
      local poliwrath = { { 3, "MOVE_SURF" }, { 4, "MOVE_STRENGTH" } }
      if from(start, "whirlislands") then poliwrath[#poliwrath + 1] = { 2, "MOVE_WHIRLPOOL" } end
      if from(start, "route27") then poliwrath[#poliwrath + 1] = { 1, "MOVE_WATERFALL" } end
      return {
        -- from Route 27 the lead trusts the player: the Sandstorm house gives its TM for that
        { "mon", "SPECIES_TYPHLOSION", 49 + bonus, { { 4, "MOVE_CUT" } }, from(start, "route27") and 255 or nil },
        { "mon", "SPECIES_PIDGEOT", 47 + bonus, { { 4, "MOVE_FLY" } } },
        { "mon", "SPECIES_AMPHAROS", 47 + bonus },
        { "mon", "SPECIES_POLIWRATH", 46 + bonus, poliwrath },
        { "mon", "SPECIES_PILOSWINE", 46 + bonus, from(start, "icepath") and { { 4, "MOVE_ROCK_SMASH" } } or nil },
      }
    elseif from(start, "mahogany") then
      -- As after the Lake of Rage: about the hideout's Rockets, its executives and Pryce.
      return {
        { "mon", "SPECIES_TYPHLOSION", 46, { { 4, "MOVE_CUT" } } },
        { "mon", "SPECIES_PIDGEOT", 44, { { 4, "MOVE_FLY" } } },
        { "mon", "SPECIES_AMPHAROS", 44 },
        { "mon", "SPECIES_POLIWRATH", 43, { { 3, "MOVE_SURF" }, { 4, "MOVE_STRENGTH" } } },
      }
    elseif from(start, "route42") then
      -- As after Jasmine: about Route 42's and 43's trainers and the RED GYARADOS.
      return {
        { "mon", "SPECIES_TYPHLOSION", 44, { { 4, "MOVE_CUT" } } },
        { "mon", "SPECIES_PIDGEOT", 42, { { 4, "MOVE_FLY" } } },
        { "mon", "SPECIES_AMPHAROS", 42 },
        { "mon", "SPECIES_POLIWRATH", 41, { { 3, "MOVE_SURF" }, { 4, "MOVE_STRENGTH" } } },
      }
    elseif from(start, "olivinegym") then
      -- As after Cianwood and Chuck: about Jasmine's levels.
      return {
        { "mon", "SPECIES_TYPHLOSION", 40 },
        { "mon", "SPECIES_PIDGEOT", 38, { { 4, "MOVE_FLY" } } },
        { "mon", "SPECIES_AMPHAROS", 38 },
        { "mon", "SPECIES_POLIWHIRL", 37, { { 3, "MOVE_SURF" }, { 4, "MOVE_STRENGTH" } } },
      }
    elseif from(start, "route40") then
      -- As after Olivine: about Route 40's swimmers; POLIWHIRL surfs (and smashes rocks in the DARK CAVE).
      local poliwhirl = { { 3, "MOVE_SURF" }, { 4, "MOVE_STRENGTH" } }
      if start == "darkcave" then poliwhirl[#poliwhirl + 1] = { 2, "MOVE_ROCK_SMASH" } end
      return {
        { "mon", "SPECIES_QUILAVA", 35 }, { "mon", "SPECIES_PIDGEOTTO", 34 }, { "mon", "SPECIES_FLAAFFY", 33 },
        { "mon", "SPECIES_POLIWHIRL", 32, poliwhirl },
      }
    elseif from(start, "route38") then -- as after Morty
      return { { "mon", "SPECIES_QUILAVA", 33 }, { "mon", "SPECIES_PIDGEOTTO", 31 }, { "mon", "SPECIES_FLAAFFY", 30 } }
    elseif from(start, "ecruteakgym") then -- as after the Burned Tower
      return { { "mon", "SPECIES_QUILAVA", 30 }, { "mon", "SPECIES_PIDGEOTTO", 28 }, { "mon", "SPECIES_FLAAFFY", 27 } }
    elseif from(start, "route37") then -- as after Goldenrod and Route 36
      return { { "mon", "SPECIES_QUILAVA", 27 }, { "mon", "SPECIES_PIDGEOTTO", 26 }, { "mon", "SPECIES_FLAAFFY", 25 } }
    elseif from(start, "ilexforest") then -- as after Azalea
      return { { "mon", "SPECIES_QUILAVA", 22 }, { "mon", "SPECIES_PIDGEOTTO", 21 }, { "mon", "SPECIES_FLAAFFY", 20 } }
    end
    -- as on arriving from Route 33
    return { { "mon", "SPECIES_QUILAVA", 18 }, { "mon", "SPECIES_PIDGEOTTO", 18 }, { "mon", "SPECIES_MAREEP", 16 } }
  end

  -- DebugSetUpJohtoStory: each block runs for the start named in `from` and for
  -- every later one, as the C's `if (start < ...) return;` chain does.
  local JOHTO_STORY = {
    { from = "azaleatown",
      { "flag", "FLAG_SYS_POKEMON_GET" },
      { "item", "ITEM_POKE_BALL", 10 }, { "item", "ITEM_POTION", 5 }, { "item", "ITEM_SUPER_POTION", 5 },
      { "var", "VAR_JOHTO_STARTER", 0 },
      { "flag", "FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL" }, { "flag", "FLAG_HIDE_ELMS_LAB_TOTODILE_BALL" },
      { "flag", "FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL" }, { "flag", "FLAG_HIDE_GOLD_AT_HOME" },
      { "flag", "FLAG_HIDE_NEW_BARK_TOWN_SILVER" },
      { "var", "VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB", 5 }, { "var", "VAR_MAP_SCENE_CHERRYGROVE_CITY", 2 },
      { "flag", "FLAG_JOHTO_BADGE01_GET" }, { "flag", "FLAG_GOT_TM_FROM_FALKNER" },
      { "item", "ITEM_EXP_SHARE", 1 }, -- both of ELM's gifts count as given: no EGG in these teams
      { "flag", "FLAG_GOT_TOGEPI_EGG_FROM_ELM" }, { "flag", "FLAG_GOT_EXP_SHARE_IN_AZALEA" },
      { "var", "VAR_MAP_SCENE_VIOLET_CITY", 3 },
      { "flag", "FLAG_HIDE_SPROUT_TOWER_SILVER" }, { "var", "VAR_MAP_SCENE_SPROUT_TOWER_3F", 1 },
      { "flag", "FLAG_WORLD_MAP_NEW_BARK_TOWN" }, { "flag", "FLAG_WORLD_MAP_CHERRYGROVE_CITY" },
      { "flag", "FLAG_WORLD_MAP_VIOLET_CITY" }, { "flag", "FLAG_WORLD_MAP_AZALEA_TOWN" },
    },
    { from = "ilexforest",
      -- Slowpoke Well cleared (as SlowpokeWell_B1F's ending does)
      { "flag", "FLAG_HIDE_SLOWPOKE_WELL_ROCKETS" }, { "flag", "FLAG_HIDE_SLOWPOKE_WELL_KURT" },
      { "flag", "FLAG_HIDE_SLOWPOKE_WELL_GOLD" }, { "flag", "FLAG_HIDE_AZALEA_TOWN_WELL_GUARD" },
      { "flag", "FLAG_HIDE_AZALEA_TOWN_ROCKETS" },
      { "clear", "FLAG_HIDE_KURTS_HOUSE_KURT" }, { "clear", "FLAG_HIDE_KURTS_HOUSE_SLOWPOKE" },
      { "flag", "FLAG_GOT_BALL_FROM_KURT" }, { "var", "VAR_MAP_SCENE_SLOWPOKE_WELL_B1F", 1 },
      { "trainer", "TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL" },
      -- Bugsy and his Gym
      { "flag", "FLAG_JOHTO_BADGE02_GET" }, { "flag", "FLAG_GOT_TM_FROM_BUGSY" },
      { "trainer", "TRAINER_LEADER_BUGSY" }, { "trainer", "TRAINER_TWINS_AMY_AND_MAY" },
      { "trainer", "TRAINER_BUG_CATCHER_BENNY" }, { "trainer", "TRAINER_BUG_CATCHER_AL" },
      { "trainer", "TRAINER_BUG_CATCHER_JOSH" },
      -- Silver fought at the west exit
      { "var", "VAR_MAP_SCENE_AZALEA_TOWN", 4 },
    },
    { from = "route37",
      -- Whitney and her Gym, Floria and the SQUIRTBOTTLE, the Sudowoodo
      { "flag", "FLAG_WORLD_MAP_GOLDENROD_CITY" }, { "flag", "FLAG_JOHTO_BADGE03_GET" },
      { "flag", "FLAG_GOT_TM45_FROM_WHITNEY" }, { "trainer", "TRAINER_LEADER_WHITNEY" },
      { "flag", "FLAG_MET_FLORIA" }, { "flag", "FLAG_TALKED_TO_FLORIA_AT_FLOWER_SHOP" },
      { "flag", "FLAG_GOT_SQUIRTBOTTLE" }, { "item", "ITEM_SQUIRTBOTTLE", 1 },
      { "flag", "FLAG_FOUGHT_SUDOWOODO" },
    },
    { from = "ecruteakgym",
      -- The Burned Tower: Silver beaten (he has Chikorita), the beasts gone, so the Gym's old man has left
      { "flag", "FLAG_BEAT_BURNED_TOWER_RIVAL" }, { "trainer", "TRAINER_SILVER_BURNED_TOWER_CHIKORITA" },
      { "flag", "FLAG_RELEASED_THE_BEASTS" },
      { "special", "InitRoamer" }, -- RAIKOU and ENTEI roam, as after the Burned Tower
      { "item", "ITEM_SUPER_POTION", 5 }, { "item", "ITEM_AWAKENING", 3 },
      { "flag", "FLAG_WORLD_MAP_ECRUTEAK_CITY" },
    },
    { from = "route38",
      -- Morty beaten: the FOGBADGE and TM30
      { "flag", "FLAG_JOHTO_BADGE04_GET" }, { "trainer", "TRAINER_LEADER_MORTY" },
      { "flag", "FLAG_GOT_TM30_FROM_MORTY" }, { "item", "ITEM_TM30", 1 },
      { "item", "ITEM_ORAN_BERRY", 1 }, -- with Route 38's and 39's, the three for Moomoo
    },
    { from = "route40",
      -- Olivine: Silver and Gold met, the HMs, Jasmine waiting for medicine for AMPHY
      { "flag", "FLAG_GOT_HM03_FROM_DANCE_THEATER" }, { "item", "ITEM_HM03", 1 },
      { "flag", "FLAG_GOT_HM04_IN_OLIVINE_CAFE" }, { "item", "ITEM_HM04", 1 },
      { "flag", "FLAG_HIDE_OLIVINE_CITY_SILVER" }, { "var", "VAR_MAP_SCENE_OLIVINE_CITY", 1 },
      { "flag", "FLAG_HIDE_OLIVINE_CITY_GOLD" }, { "var", "VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD", 1 },
      { "flag", "FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS" },
      { "item", "ITEM_SUPER_POTION", 5 },
      { "flag", "FLAG_WORLD_MAP_OLIVINE_CITY" },
    },
    { from = "olivinegym",
      -- Cianwood: Suicune and Eusine seen, the SECRETPOTION used on AMPHY, Chuck beaten
      { "flag", "FLAG_WORLD_MAP_CIANWOOD_CITY" }, { "var", "VAR_MAP_SCENE_CIANWOOD_CITY", 1 },
      { "flag", "FLAG_HIDE_CIANWOOD_CITY_SUICUNE" }, { "flag", "FLAG_HIDE_CIANWOOD_CITY_EUSINE" },
      { "flag", "FLAG_GOT_SECRETPOTION" }, { "flag", "FLAG_HEALED_AMPHY" },
      { "flag", "FLAG_HIDE_OLIVINE_LIGHTHOUSE_JASMINE" }, { "clear", "FLAG_HIDE_OLIVINE_GYM_JASMINE" },
      { "flag", "FLAG_JOHTO_BADGE05_GET" }, { "trainer", "TRAINER_LEADER_CHUCK" },
      { "flag", "FLAG_HIDE_CIANWOOD_GYM_BOULDER" },
      { "flag", "FLAG_GOT_TM01_FROM_CHUCK" }, { "item", "ITEM_TM01", 1 },
      { "flag", "FLAG_GOT_HM02_FROM_CHUCKS_WIFE" }, { "item", "ITEM_HM02", 1 },
      { "item", "ITEM_HYPER_POTION", 5 }, { "item", "ITEM_FULL_HEAL", 3 },
    },
    { from = "route42",
      -- Jasmine beaten: the MINERALBADGE and TM23; HM01 (from Ilex Forest) for Route 42's Cut tree
      { "flag", "FLAG_JOHTO_BADGE06_GET" }, { "trainer", "TRAINER_LEADER_JASMINE" },
      { "flag", "FLAG_GOT_TM23_FROM_JASMINE" }, { "item", "ITEM_TM23", 1 },
      { "flag", "FLAG_GOT_HM01_FROM_CHARCOAL_MASTER" }, { "item", "ITEM_HM01", 1 },
      { "item", "ITEM_ULTRA_BALL", 10 },
      { "money", 5000 }, -- enough for Team Rocket's toll, five times over
    },
    { from = "mahogany",
      -- The Lake of Rage: Suicune ran off Route 42, the RED GYARADOS beaten, Lance waits in the shop
      { "flag", "FLAG_WORLD_MAP_MAHOGANY_TOWN" }, { "var", "VAR_MAP_SCENE_ROUTE42", 1 },
      { "flag", "FLAG_HIDE_ROUTE42_SUICUNE" }, { "flag", "FLAG_SAW_RED_GYARADOS" },
      { "flag", "FLAG_HIDE_LAKE_OF_RAGE_RED_GYARADOS" }, { "item", "ITEM_RED_SCALE", 1 },
      { "flag", "FLAG_DECIDED_TO_HELP_LANCE" }, { "flag", "FLAG_HIDE_LAKE_OF_RAGE_LANCE" },
      { "var", "VAR_MAP_SCENE_MAHOGANY_MART", 1 },
      { "item", "ITEM_FULL_RESTORE", 3 },
    },
    { from = "mahoganygym",
      -- The hideout cleared (Lance gone, HM09): the way into Pryce's Gym is free
      { "flag", "FLAG_UNCOVERED_MAHOGANY_MART_STAIRS" }, { "var", "VAR_MAP_SCENE_MAHOGANY_MART", 2 },
      { "flag", "FLAG_HIDE_MAHOGANY_MART_LANCE" },
      { "var", "VAR_MAP_SCENE_TEAM_ROCKET_BASE_B2F", 3 }, { "var", "VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F", 3 },
      { "flag", "FLAG_HIDE_ROUTE43_GATE_ROCKETS" }, { "flag", "FLAG_CLEARED_ROCKET_HIDEOUT" },
      { "flag", "FLAG_HIDE_MAHOGANY_TOWN_FISHER" }, -- he stood in front of the Gym door
      -- the hideout as the player leaves it: nobody left inside, the cameras off, the doors open
      { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B2F_LANCE" }, { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B2F_DRAGONITE" },
      { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B2F_EXECUTIVE" }, { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B3F_LANCE" },
      { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_B3F_EXECUTIVE" }, { "flag", "FLAG_HIDE_TEAM_ROCKET_BASE_SILVER" },
      { "flag", "FLAG_TURNED_OFF_SECURITY_CAMERAS" },
      { "flag", "FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE" }, { "flag", "FLAG_OPENED_DOOR_TO_ROCKET_HIDEOUT_TRANSMITTER" },
      { "flag", "FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_1" }, { "flag", "FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_2" },
      { "flag", "FLAG_TEAM_ROCKET_BASE_B2F_ELECTRODE_3" },
      { "flag", "FLAG_GOT_HM09" }, { "item", "ITEM_HM09", 1 },
    },
    { from = "radiotower",
      -- Pryce beaten (GLACIERBADGE, TM13), the broadcast heard
      { "flag", "FLAG_JOHTO_BADGE07_GET" }, { "trainer", "TRAINER_LEADER_PRYCE" },
      { "flag", "FLAG_GOT_TM13_FROM_PRYCE" }, { "item", "ITEM_TM13", 1 },
      { "var", "VAR_MAP_SCENE_MAHOGANY_TOWN", 2 }, { "flag", "FLAG_RADIO_TOWER_TAKEOVER" },
      { "item", "ITEM_HYPER_POTION", 5 }, { "item", "ITEM_REVIVE", 3 },
      { "money", 20000 },
    },
    { from = "tintower",
      -- The Radio Tower cleared: the Director's Clear Bell
      { "flag", "FLAG_CLEARED_RADIO_TOWER" }, { "var", "VAR_MAP_SCENE_RADIO_TOWER_5F", 2 },
      { "item", "ITEM_CLEAR_BELL", 1 },
    },
    { from = "whirlislands", { "item", "ITEM_SILVER_WING", 1 } },
    { from = "blackthorn", { "item", "ITEM_HM07", 1 } }, -- the Ice Path's
    { from = "route45",
      -- Clair beaten (her Gym's trainers with her, the old man gone from the Den's door), the
      -- elder's test passed: the RISINGBADGE, then TM02 from Clair
      { "trainer", "TRAINER_LEADER_CLAIR" }, { "trainer", "TRAINER_COOLTRAINER_PAUL_BLACKTHORN" },
      { "trainer", "TRAINER_COOLTRAINER_MIKE" }, { "trainer", "TRAINER_COOLTRAINER_CODY" },
      { "trainer", "TRAINER_COOLTRAINER_LOLA" }, { "trainer", "TRAINER_COOLTRAINER_FRAN" },
      { "flag", "FLAG_HIDE_BLACKTHORN_CITY_GRAMPS" }, { "var", "VAR_MAP_SCENE_DRAGON_SHRINE", 1 },
      { "flag", "FLAG_JOHTO_BADGE08_GET" },
      { "flag", "FLAG_GOT_TM02_FROM_CLAIR" }, { "item", "ITEM_TM02", 1 },
    },
  }

  -- DebugFinishAzaleaTown is the story's block from ILEX FOREST.
  for _, block in ipairs(JOHTO_STORY) do if block.from == "ilexforest" then DONE = block end end

  -- DebugSetUpJohtoStart.
  local function johtoStart(row)
    local start = row[1]
    local steps = { { "money", 50000 }, { "flag", "FLAG_RECEIVED_JOHTO_SUMMONS" }, { "theft" } }
    local function add(list) for _, step in ipairs(list) do steps[#steps + 1] = step end end
    add(johtoParty(start))
    for _, block in ipairs(JOHTO_STORY) do
      if from(start, block.from) then add(block) end
    end
    if start == "league" then
      -- Through the gate and Victory Road: the badges checked, GOLD beaten (he
      -- has TOTODILE), the Plateau reached
      add({
        { "var", "VAR_MAP_SCENE_VICTORY_ROAD_GATE", 1 }, { "var", "VAR_MAP_SCENE_VICTORY_ROAD_JOHTO", 1 },
        { "trainer", "TRAINER_GOLD_VICTORY_ROAD_TOTODILE" }, { "flag", "FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO" },
        { "item", "ITEM_FULL_RESTORE", 10 }, { "item", "ITEM_REVIVE", 5 },
      })
    end
    add({ { "heal", "HEAL_LOCATION_" .. row[5] }, { "warp", row[2], row[3], row[4] } })
    return steps
  end

  ---------------------------------------------------------------- the list (enum DebugScenario, cheats.c)

  local LABELS = {
    azaleatown = "AZALEA TOWN", ilexforest = "ILEX FOREST", route34 = "ROUTE 34", route37 = "ROUTE 37",
    ecruteakgym = "ECRUTEAK GYM", route38 = "ROUTE 38", mtmortar = "MT.MORTAR", route40 = "ROUTE 40", darkcave = "DARK CAVE", olivinegym = "OLIVINE GYM",
    route42 = "ROUTE 42", mahogany = "MAHOGANY TOWN", mahoganygym = "PRYCE'S GYM", radiotower = "RADIO TOWER",
    whirlislands = "WHIRL ISLANDS", tintower = "TIN TOWER", icepath = "ICE PATH", blackthorn = "BLACKTHORN CITY",
    route45 = "ROUTE 45", route27 = "ROUTE 27", victoryroad = "VICTORY RD", league = "JOHTO LEAGUE",
  }
  local scenarios, steps = {}, {}
  local function define(name, label, build)
    scenarios[#scenarios + 1] = { name = name, label = label }
    steps[name] = build
  end
  define("summons", "OAK'S SUMMONS", function() return summons(false) end)
  define("sendoff", "SEND-OFF", function() return summons(true) end)
  define("violetcity", "VIOLET CITY", function() return VIOLET_CITY end)
  for _, row in ipairs(JOHTO) do define(row[1], LABELS[row[1]], function() return johtoStart(row) end) end
  for _, row in ipairs({ { "reclamation", "RECLAMATION" }, { "magnettrain", "MAGNET TRAIN" }, { "rainbowwing", "RAINBOW WING" },
    { "hooh", "HO-OH" }, { "celebi", "CELEBI" }, { "masters", "MASTERS" }, { "masterselite", "MASTERS ELITE4" },
    { "mtsilver", "MT. SILVER" }, { "oak", "PROF. OAK" } }) do
    define(row[1], row[2], function() return reclamation(row[1]) end)
  end
  out.scenarios = scenarios

  -- DebugSetUpStart, on a new game that has reached the field (flags and
  -- variables live in the script engine's store, which exists from then on).
  -- Returns what the mod could not do yet (a special no part has ported).
  function out.scenario(name)
    local build = assert(steps[name], "no scenario " .. tostring(name))
    local session = ctx.session()
    assert(session and Space.store, "a scenario needs a game on the field")
    assert(#session.party == 0 and not ctx.state().stolen, "a scenario starts from a new game")
    notPorted = {}
    run(KANTO_CHAMPION)
    run(build())
    ctx.state().scenario = name
    return notPorted
  end

  ---------------------------------------------------------------- starting one

  local pending -- the scenario to apply once the new game is on the field
  ctx.onFrame(function()
    if not pending or not Space.store then return end
    local name = pending
    pending = nil
    for _, missing in ipairs(out.scenario(name)) do print("[pokemontbd] scenario " .. name .. ": not ported: " .. missing) end
  end)

  -- DebugResetScenarioData + CB2_NewGame: a new game from inside a running one,
  -- keeping the trainer's name and sprite.
  function out.freshGame(trainer)
    local session = ctx.session()
    -- The engine keeps its flag and variable store across a new game started
    -- from a running one: left alone, it is written into the new save (every
    -- badge inherited) or, on the same map, simply kept. Closing the script space
    -- first writes it to the old save, and the new game loads its own.
    Space.deactivate()
    ctx.game():_handleBootAction({
      action = "new_game",
      name = trainer or (session and session.name) or "DEBUG", -- StartNewGameScene's debug name
      gender = session and session.gender or 0,
    })
  end
  function out.startScenario(name, trainer)
    assert(steps[name], "no scenario " .. tostring(name))
    pending = name
    out.freshGame(trainer)
  end

  -- The launch option: `scenario.txt` in the save folder (tools/native.py writes it).
  mod.events:on("game.ready", function(e)
    local name = love.filesystem.read("scenario.txt")
    if not name then return end
    love.filesystem.remove("scenario.txt")
    name = name:match("^%s*(%S+)")
    if not steps[name] then
      print("[pokemontbd] scenario.txt names no scenario: " .. tostring(name))
      return
    end
    out.startScenario(name, "DEBUG")
  end)

  -- The picker: cheats.c shows seven rows; here six scenarios and MORE.
  local PAGE = 6
  function out.openScenarioPicker(page)
    local Choice = require("src.ui.game3.choice")
    page = page or 0
    local first = page * PAGE
    local labels = {}
    for i = first + 1, math.min(first + PAGE, #scenarios) do labels[#labels + 1] = scenarios[i].label end
    labels[#labels + 1] = "MORE"
    Choice.multi(labels, 0, function(picked)
      if picked == 127 then return end -- B
      if picked == #labels - 1 then return out.openScenarioPicker(first + PAGE < #scenarios and page + 1 or 0) end
      out.startScenario(scenarios[first + picked + 1].name)
    end, { left = 13, top = 1 })
  end
  mod.hooks:wrap("ui.start_menu.items", function(next, g, items)
    items = next(g, items)
    table.insert(items, #items, {
      id = "tbd_scenarios", label = "SCENARIOS",
      onSelect = function()
        require("src.ui.game3.start_menu").close()
        out.openScenarioPicker()
      end,
    })
    return items
  end)
end
