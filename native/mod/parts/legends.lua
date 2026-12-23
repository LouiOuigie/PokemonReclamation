-- The smaller script functions the ROM hack wrote in C (the rest are in
-- roamers.lua, masters.lua and the story parts), and the C that reaches them.
--   party_menu.c     CheckBadgeForFieldMove, and the same badge rule for the party menu and SURF
--   celebi.c         DoCelebiFlight, SetCelebiMoves; KURT finishes with the GS BALL once out of town
--   wild_encounter.c CountCaughtUnown; the Ruins of Alph's Unown letters and the record of them
--   unown_puzzle.c   UnownPuzzle: SIMPLIFIED, a YES/NO instead of the sliding-panel screen
--   headbutt_tree.c  HeadbuttTreeEncounter, and A on a tree (field_control_avatar.c)
--   kenya.c          GiveKenya, TakeKenya
--   field_specials.c PokeSeer_ReadMon, PartyMonHoldsItem
--   daycare.c        GetDueStarterEgg
--   bug_contest.c    BugContest_*: SIMPLIFIED battles (FireRed's own menu with 20 SAFARI BALLS
--                    in the BAG instead of FIGHT / BALL / POKEMON / RUN with PARK BALLS)
return function(mod, ctx)
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Party = require("src.core.game3.party")
  local Pokemon = require("src.core.game3.pokemon")
  local Bag = require("src.core.game3.bag")
  local Dex = require("src.core.game3.dex")
  local Field = require("src.core.game3.field")
  local FieldMoves = require("src.core.game3.field_moves")
  local Player = require("src.core.game3.player")
  local Encounters = require("src.core.game3.encounters")
  local VirtualObjects = require("src.core.game3.virtual_objects")
  local BattleBridge = require("src.core.game3.battle_bridge")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local MapCatalog = require("src.import.gba.map_catalog")
  local MapSections = require("src.import.gba.map_sections_extract")
  local Rng = require("src.core.game3.rng")
  local C = ctx.C
  local out = ctx.exports

  -- A script's own variables (VAR_0x8004, VAR_RESULT...) live in the running script.
  local function get(script, name) return tonumber(Flags.getVar(Space.store, script, C.vars[name])) or 0 end
  local function set(script, name, value) Flags.setVar(Space.store, script, C.vars[name], value) end
  local function buffer(script, adapters, index, text)
    if adapters and adapters.setStringVar then adapters.setStringVar(index, text) end
    script.stringVars = script.stringVars or {}
    script.stringVars[index] = text
  end
  local function map(pret) return assert(MapCatalog.pretToEngine(pret), "no map " .. pret) end
  local function mapDef() return ctx.game().data.maps[ctx.session().map] end
  local function speciesName(mon) return Pokemon.name(mon.species) end

  ---------------------------------------------------------------- badges and field moves

  -- IsPlayerInJohto: Johto's map groups come after FireRed's.
  local johtoMaps
  local function inJohto()
    if not johtoMaps then
      johtoMaps = {}
      local first = math.floor(C.maps.MAP_NEW_BARK_TOWN / 256)
      for _, value in pairs(C.maps) do
        local group = math.floor(value / 256)
        if group >= first and group < 127 then -- 127 is MAP_DYNAMIC and friends
          johtoMaps[assert(MapCatalog.mapIdFor(group, value % 256))] = true
        end
      end
    end
    return johtoMaps[ctx.session().map] == true
  end

  -- HasBadgeForFieldMove: Johto's moves unlock with Johto badges in Crystal's order.
  local KANTO_BADGE = { FLASH = 1, CUT = 2, FLY = 3, STRENGTH = 4, SURF = 5, ROCK_SMASH = 6, WATERFALL = 7 }
  local JOHTO_BADGE = { FLASH = 1, CUT = 2, STRENGTH = 3, SURF = 4, FLY = 5, ROCK_SMASH = 0, WATERFALL = 8 }
  local function hasBadgeFor(key)
    -- HM09 has no Kanto badge: the GLACIERBADGE everywhere.
    if key == "WHIRLPOOL" then return ctx.flag("FLAG_JOHTO_BADGE07_GET") end
    if not KANTO_BADGE[key] then return true end
    if not inJohto() then return ctx.flag("FLAG_BADGE0" .. KANTO_BADGE[key] .. "_GET") end
    if JOHTO_BADGE[key] == 0 then return true end
    return ctx.flag("FLAG_JOHTO_BADGE0" .. JOHTO_BADGE[key] .. "_GET")
  end
  out.hasBadgeFor = hasBadgeFor

  local engineHasBadge = FieldMoves.hasBadge
  FieldMoves.hasBadge = function(context, key)
    if not (KANTO_BADGE[key] and Space.store and ctx.session() and ctx.session().map) then return engineHasBadge(context, key) end
    return hasBadgeFor(key)
  end

  ctx.special("CheckBadgeForFieldMove", function(script)
    local move = get(script, "VAR_0x8004")
    if move == C.moves.MOVE_WHIRLPOOL then return hasBadgeFor("WHIRLPOOL") and 1 or 0 end
    for key in pairs(KANTO_BADGE) do
      if move == C.moves["MOVE_" .. key] then return hasBadgeFor(key) and 1 or 0 end
    end
    return 1
  end)

  ---------------------------------------------------------------- CELEBI

  -- Crystal's flight: down from above the trees, swaying less and less, to hover
  -- above the player's head. The C flies a sprite; here a virtual object.
  local CELEBI_ID, FLIGHT, HOVER = 250, 260, 40
  local flying -- frames flown, nil when CELEBI is not out
  local function celebiAway()
    if flying then VirtualObjects.remove(CELEBI_ID) end
    flying = nil
  end
  ctx.special("DoCelebiFlight", function(script)
    local x, y = Player.cellX, Player.cellY - 1
    local rec = VirtualObjects.spawn(CELEBI_ID, 146, x, y, 15) -- OBJ_EVENT_GFX_CELEBI
    flying = 0
    local function place()
      local t = math.min(flying, FLIGHT)
      local left = FLIGHT - t
      rec.px = x * 16 + math.sin(t * 3 / 128 * math.pi) * 60 * left / FLIGHT
      rec.py = y * 16 - 80 * left / FLIGHT + math.sin(flying * 6 / 128 * math.pi) * 3
    end
    place()
    script.stateWait = function()
      flying = flying + 1
      place()
      return flying >= FLIGHT + HOVER
    end
  end)
  mod.events:on("battle.started", celebiAway)

  -- Its moves at level 70 would include PERISH SONG.
  ctx.special("SetCelebiMoves", function()
    local wild = assert(Encounters._pendingWild, "SetCelebiMoves without seteventmon")
    wild.moves = { ctx.move("RECOVER"), ctx.move("ANCIENT_POWER"), ctx.move("FUTURE_SIGHT"), ctx.move("HEAL_BELL") }
  end)

  ---------------------------------------------------------------- the Ruins of Alph

  local function bits()
    return ctx.var("VAR_UNOWN_CAUGHT_A_TO_P"), ctx.var("VAR_UNOWN_CAUGHT_Q_TO_Z")
  end
  ctx.special("CountCaughtUnown", function()
    local count = 0
    for _, v in ipairs({ bits() }) do
      while v > 0 do
        count, v = count + v % 2, math.floor(v / 2)
      end
    end
    return count
  end)

  -- sJohtoUnownLetterSets: each solved puzzle adds its letters (A = 0).
  local LETTERS = { { "FLAG_SOLVED_KABUTO_PUZZLE", 0, 10 }, { "FLAG_SOLVED_OMANYTE_PUZZLE", 11, 17 },
    { "FLAG_SOLVED_AERODACTYL_PUZZLE", 18, 22 }, { "FLAG_SOLVED_HO_OH_PUZZLE", 23, 25 } }
  local function solvedLetters()
    local letters = {}
    for _, row in ipairs(LETTERS) do
      if ctx.flag(row[1]) then
        for letter = row[2], row[3] do letters[#letters + 1] = letter end
      end
    end
    return letters
  end
  -- Outside the Tanoby Ruins, an Unown is Johto's: none until a puzzle is solved,
  -- then one of the solved letters.
  mod.hooks:wrap("encounter.species", function(next, enc, context)
    enc = next(enc, context)
    if not (enc and (enc.species == "UNOWN" or enc.speciesId == C.species.SPECIES_UNOWN)) then return enc end
    if tostring(context.mapId):find("TANOBY") then return enc end
    local letters = solvedLetters()
    if #letters == 0 then return nil end
    local want = letters[(Rng.Random() % #letters) + 1]
    local personality
    repeat personality = Rng.Random32() until Pokemon.unownLetter(personality) == want
    enc.personality = personality
    return enc
  end)

  local function recordUnown(mon)
    if not mon or tonumber(mon.species) ~= C.species.SPECIES_UNOWN then return end
    local letter = Pokemon.unownLetter(mon.personality)
    local low, high = bits()
    if letter < 16 then
      ctx.setVar("VAR_UNOWN_CAUGHT_A_TO_P", bit.bor(low, bit.lshift(1, letter)))
    elseif letter < 26 then
      ctx.setVar("VAR_UNOWN_CAUGHT_Q_TO_Z", bit.bor(high, bit.lshift(1, letter - 16)))
    end
  end

  -- SIMPLIFIED: VAR_0x8004 is the chamber; VAR_RESULT TRUE when the picture is made.
  ctx.special("UnownPuzzle", function(script)
    local done = false
    script.stateWait = function() return done end
    set(script, "VAR_RESULT", 0)
    Message.show("Sliding panels of an old picture.\nPut them in their places?", function()
      Choice.yesNo(function(yes)
        Message.close()
        set(script, "VAR_RESULT", yes and 1 or 0)
        done = true
      end)
    end)
  end)

  ---------------------------------------------------------------- Headbutt trees

  local FOREST_TREES = { 0x290, 0x292, 0x298, 0x29A, 0x2A0, 0x2A2, 0x2A3, 0x2A5 }
  local TREES = { 0x00E, 0x00F, 0x014, 0x015, 0x016, 0x017, 0x01C, 0x01D, 0x01E, 0x01F, 0x024, 0x025, 0x026, 0x027 }
  -- { rate, species }: Crystal's lists, level 10 plus the map's bonus.
  local function list(text)
    local rows = {}
    for rate, species in text:gmatch("(%d+) (%u+)") do rows[#rows + 1] = { tonumber(rate), "SPECIES_" .. species } end
    return rows
  end
  local FOREST = list("50 HOOTHOOT 15 PINECO 15 PINECO 10 NOCTOWL 5 BUTTERFREE 5 BEEDRILL")
  local FOREST_RARE = list("50 HOOTHOOT 15 CATERPIE 15 WEEDLE 10 HOOTHOOT 5 METAPOD 5 KAKUNA")
  local ROUTE = list("50 HOOTHOOT 15 SPINARAK 15 LEDYBA 10 EXEGGCUTE 5 EXEGGCUTE 5 EXEGGCUTE")
  local KANTO = list("50 HOOTHOOT 15 EKANS 15 HOOTHOOT 10 EXEGGCUTE 5 EXEGGCUTE 5 EXEGGCUTE")
  local ROUTE_RARE = list("50 HOOTHOOT 15 PINECO 15 PINECO 10 EXEGGCUTE 5 EXEGGCUTE 5 EXEGGCUTE")
  local TOWN = list("50 SPEAROW 15 EKANS 15 SPEAROW 10 AIPOM 5 AIPOM 5 AIPOM")
  local CANYON = list("50 SPEAROW 15 SPEAROW 15 SPEAROW 10 AIPOM 5 AIPOM 5 AIPOM")
  local TOWN_RARE = list("50 SPEAROW 15 HERACROSS 15 HERACROSS 10 AIPOM 5 AIPOM 5 AIPOM")
  local HEADBUTT = {} -- engine map id -> { trees, common, rare, level bonus }
  for _, row in ipairs({
    { "IlexForest", FOREST_TREES, FOREST, FOREST_RARE, 8 }, { "Route29", TREES, ROUTE, ROUTE_RARE, 0 },
    { "Route30", TREES, ROUTE, ROUTE_RARE, 1 }, { "Route31", TREES, ROUTE, ROUTE_RARE, 2 },
    { "Route32", TREES, KANTO, ROUTE_RARE, 6 }, { "Route34", TREES, ROUTE, ROUTE_RARE, 8 },
    { "Route35", TREES, ROUTE, ROUTE_RARE, 8 }, { "Route36", TREES, ROUTE, ROUTE_RARE, 8 },
    { "Route37", TREES, ROUTE, ROUTE_RARE, 8 }, { "AzaleaTown", TREES, TOWN, TOWN_RARE, 8 },
    { "Route33", TREES, TOWN, TOWN_RARE, 8 }, { "Route46", TREES, CANYON, TOWN_RARE, 0 },
  }) do
    local trees = {}
    for _, id in ipairs(row[2]) do trees[id] = true end
    HEADBUTT[map(row[1])] = { trees = trees, common = row[3], rare = row[4], bonus = row[5] }
  end

  local DELTA = { down = { 0, 1 }, up = { 0, -1 }, left = { -1, 0 }, right = { 1, 0 } }
  local function facedTree()
    local here = HEADBUTT[ctx.session().map]
    if not here then return nil end
    local d = DELTA[Player.facing]
    local x, y = Player.cellX + d[1], Player.cellY + d[2]
    local layout = mapDef().midLayout
    if x < 0 or y < 0 or x >= layout.width or y >= layout.height then return nil end
    return here.trees[layout:midAt(x, y)] and here or nil, x, y
  end
  out.facedTree = facedTree

  local interact = Field.interact
  Field.interact = function(game)
    if interact(game) then return true end
    if not (Field.running and Space.active and Space.vm and not Space.vm:isRunning()) or Field.locked or Player.moving then
      return false
    end
    if require("src.core.game3.runtime").uiBusy() or not facedTree() then return false end
    return Space.startScript("EventScript_HeadbuttTree") and true or false
  end

  -- VAR_RESULT TRUE and the wild Pokemon prepared (dowildbattle) if one falls out.
  ctx.special("HeadbuttTreeEncounter", function(script)
    set(script, "VAR_RESULT", 0)
    local here, x, y = facedTree()
    if not here then return end
    -- GetTreeScore: the same tree is rare, good or poor by the player's Trainer ID.
    local coord = math.floor((x * y + x + y) / 5) % 10
    local diff = coord - (tonumber(ctx.session().trainerId) or 0) % 0x10000 % 10
    if diff < 0 then diff = diff + 10 end
    local rare = diff == 0
    local chance = rare and 8 or diff < 5 and 5 or 1
    if Rng.Random() % 10 >= chance then return end
    local roll = Rng.Random() % 100
    for _, row in ipairs(rare and here.rare or here.common) do
      roll = roll - row[1]
      if roll < 0 then
        Encounters.setWildBattle(C.species[row[2]], 10 + here.bonus)
        set(script, "VAR_RESULT", 1)
        return
      end
    end
  end)

  ---------------------------------------------------------------- KENYA

  local KENYA_LEVEL, RANDY_OT_ID = 18, 10305
  local function isKenya(mon)
    return mon.species == C.species.SPECIES_SPEAROW and not mon.isEgg and mon.nickname == "KENYA" and mon.otName == "RANDY"
  end
  ctx.special("GiveKenya", function(script)
    local session = ctx.session()
    if #session.party >= 6 then return set(script, "VAR_RESULT", 2) end -- MON_CANT_GIVE
    local scratch = setmetatable({ party = {}, dex = { seen = {}, owned = {}, caught = {} } }, { __index = session })
    local ok, _, mon = Party.giveMon(scratch, C.species.SPECIES_SPEAROW, KENYA_LEVEL, "KENYA")
    assert(ok and mon, "could not create KENYA")
    mon.otName, mon.ot, mon.otId, mon.otSecretId, mon.otGender = "RANDY", "RANDY", RANDY_OT_ID, 0, 0
    session.party[#session.party + 1] = mon
    Dex.setCaught(session.dex, C.species.SPECIES_SPEAROW)
    set(script, "VAR_RESULT", 0) -- MON_GIVEN_TO_PARTY
  end)
  -- VAR_RESULT: 0 not in the party, 1 the only Pokemon (kept), 2 taken.
  ctx.special("TakeKenya", function(script)
    local party = ctx.session().party
    for i, mon in ipairs(party) do
      if isKenya(mon) then
        if #party == 1 then return set(script, "VAR_RESULT", 1) end
        table.remove(party, i)
        return set(script, "VAR_RESULT", 2)
      end
    end
    set(script, "VAR_RESULT", 0)
  end)

  ---------------------------------------------------------------- the Poke Seer, items, eggs

  -- The party slot is VAR_0x8004. Returns 0 egg, 1 met here, 2 hatched, 3 traded,
  -- 4 no place to tell; VAR_0x8005: how much it has grown since (0-4).
  ctx.special("PokeSeer_ReadMon", function(script, adapters)
    local session = ctx.session()
    local mon = assert(session.party[get(script, "VAR_0x8004") + 1], "PokeSeer_ReadMon: no such Pokemon")
    if mon.isEgg then return 0 end
    local met, metAt = tonumber(mon.metLevel) or 0, tonumber(mon.metLocation) or 0
    local grown = mon.level - met
    buffer(script, adapters, 1, (mon.nickname and mon.nickname ~= "") and mon.nickname or speciesName(mon))
    buffer(script, adapters, 3, tostring(met))
    set(script, "VAR_0x8005", grown < 10 and 0 or grown < 30 and 1 or grown < 60 and 2 or grown < 90 and 3 or 4)
    if metAt == 0xFF or metAt == 0xFE then return 4 end
    local info = MapSections.getInfo(metAt, nil, 0)
    buffer(script, adapters, 2, info and info.name or "")
    if mon.otId ~= session.trainerId then
      buffer(script, adapters, 3, mon.otName or "")
      return 3
    end
    return met == 0 and 2 or 1
  end)

  ctx.special("PartyMonHoldsItem", function(script)
    local item = get(script, "VAR_0x8004")
    for _, mon in ipairs(ctx.session().party) do
      if tonumber(mon.item or mon.heldItem or 0) == item then return 1 end
    end
    return 0
  end)

  -- The Day-Care Man's starter Egg: eggs 1 and 2 are the two Johto starters not
  -- picked, 3 and 4 the Kanto ones; egg N is due at 2N Johto badges.
  local JOHTO_STARTERS = { "CYNDAQUIL", "TOTODILE", "CHIKORITA" }
  local KANTO_STARTERS = { "BULBASAUR", "SQUIRTLE", "CHARMANDER" }
  ctx.special("GetDueStarterEgg", function()
    local given = ctx.var("VAR_STARTER_EGGS_GIVEN")
    if given >= 4 then return 0 end
    local badges = 0
    for i = 1, 8 do badges = badges + (ctx.flag("FLAG_JOHTO_BADGE0" .. i .. "_GET") and 1 or 0) end
    if badges < 2 * (given + 1) then return 0 end
    local own = ctx.var(given < 2 and "VAR_JOHTO_STARTER" or "VAR_STARTER_MON")
    return ctx.species((given < 2 and JOHTO_STARTERS or KANTO_STARTERS)[(own + 1 + given % 2) % 3 + 1])
  end)

  ---------------------------------------------------------------- the Bug-Catching Contest

  local OFF, RUNNING = 0, 1
  local BALLS, SECONDS = 20, 20 * 60
  local BALL = C.items.ITEM_SAFARI_BALL
  -- Crystal's contestants: { name, { species, score } x3 } (data/events/bug_contest_winners.asm)
  local CONTESTANTS = {}
  for name, catches in ([[BUG CATCHER DON:KAKUNA 300 METAPOD 285 CATERPIE 226
BUG CATCHER ED:BUTTERFREE 286 BUTTERFREE 251 CATERPIE 237
COOLTRAINER NICK:SCYTHER 357 BUTTERFREE 349 PINSIR 368
POKéFAN WILLIAM:PINSIR 332 BUTTERFREE 324 VENONAT 321
BUG CATCHER BENNY:BUTTERFREE 318 WEEDLE 295 CATERPIE 285
CAMPER BARRY:PINSIR 366 VENONAT 329 KAKUNA 314
PICNICKER CINDY:BUTTERFREE 341 METAPOD 301 CATERPIE 264
BUG CATCHER JOSH:SCYTHER 326 BUTTERFREE 292 METAPOD 282
YOUNGSTER SAMUEL:WEEDLE 270 PINSIR 282 CATERPIE 251
SCHOOL KID KIPP:VENONAT 267 PARAS 254 KAKUNA 259]]):gmatch("([^\n:]+):([^\n]+)") do
    local row = { name = name }
    for species, score in catches:gmatch("(%u+) (%d+)") do row[#row + 1] = { "SPECIES_" .. species, tonumber(score) } end
    CONTESTANTS[#CONTESTANTS + 1] = row
  end

  -- In the save (the C keeps it in memory and takes SAVE off the START menu).
  local function contest() return ctx.state().contest end
  local function running() return Space.store ~= nil and contest() ~= nil and ctx.var("VAR_BUG_CONTEST") == RUNNING end
  local function clock()
    local t = ctx.session().playtime or ctx.session().playTime or {}
    return (t.hours or 0) * 3600 + (t.minutes or 0) * 60 + (t.seconds or 0)
  end
  local function ballsLeft() return Bag.get(ctx.session().bag, BALL) end
  local function takeBalls()
    local n = ballsLeft()
    if n > 0 then Bag.remove(ctx.session().bag, BALL, n) end
  end
  local queued -- a script the C starts once the field is free
  local function queue(name) queued = name end

  ctx.special("BugContest_Enter", function(script)
    local party = ctx.session().party
    local lead = assert(party[1], "a contest without a party")
    if lead.isEgg then return set(script, "VAR_RESULT", 2) end
    if lead.hp == 0 then return set(script, "VAR_RESULT", 1) end
    local state = { held = {}, endTime = clock() + SECONDS, contestants = {} }
    while #party > 1 do table.insert(state.held, 1, table.remove(party)) end
    local n = 0
    while n < 5 do
      local i = Rng.Random() % #CONTESTANTS + 1
      if not state.contestants[i] then state.contestants[i], n = true, n + 1 end
    end
    takeBalls()
    assert(Bag.add(ctx.session().bag, BALL, BALLS), "no room for the contest's balls")
    ctx.state().contest = state
    ctx.setVar("VAR_BUG_CONTEST", RUNNING)
    set(script, "VAR_RESULT", 0)
  end)
  ctx.special("BugContest_GetPartyCount", function(script) set(script, "VAR_RESULT", #ctx.session().party) end)
  ctx.special("BugContest_BufferMinutesLeft", function(script, adapters)
    buffer(script, adapters, 1, tostring(math.max(0, math.ceil((contest().endTime - clock()) / 60))))
  end)
  ctx.special("BugContest_GetBallsLeft", function(script) set(script, "VAR_RESULT", ballsLeft()) end)

  ctx.special("BugContest_TakeCatch", function(script, adapters)
    local state = assert(contest(), "no contest")
    local pending = state.pending
    if not pending then return set(script, "VAR_RESULT", 0) end
    buffer(script, adapters, 1, speciesName(pending))
    if not state.caught then
      state.caught, state.pending = pending, nil
      return set(script, "VAR_RESULT", 1)
    end
    buffer(script, adapters, 2, speciesName(state.caught))
    buffer(script, adapters, 3, tostring(state.caught.level))
    set(script, "VAR_RESULT", 2)
  end)
  ctx.special("BugContest_SwitchCatch", function()
    local state = contest()
    state.caught, state.pending = state.pending, nil
  end)

  -- FLAG_TEMP_1 + i hides contestant i unless it takes part and VAR_BUG_CONTEST is VAR_0x8004.
  ctx.special("BugContest_HideContestants", function(script)
    local on = contest() and ctx.var("VAR_BUG_CONTEST") == get(script, "VAR_0x8004")
    for i = 1, #CONTESTANTS do
      if not (on and contest().contestants[i]) then ctx.setFlag(C.flags.FLAG_TEMP_1 + i - 1, true) end
    end
    -- The C runs this before the people appear; this engine has placed them already.
    require("src.core.game3.objects").refreshVisibility()
  end)

  local function playerScore(mon)
    if not mon then return 0 end
    local iv = mon.ivs or {}
    local function second(v) return math.floor((v or 0) / 2) % 2 end
    return mon.maxHp * 4 + mon.attack + mon.defense + mon.speed + mon.spAtk + mon.spDef
      + second(iv.def) * 16 + second(iv.atk) * 8 + second(iv.spa) * 4 + second(iv.spe)
      + math.floor(mon.hp / 8) + ((tonumber(mon.item or mon.heldItem) or 0) ~= 0 and 1 or 0)
  end
  out.contestScore = playerScore

  ctx.special("BugContest_Judge", function(script)
    local state = assert(contest(), "no contest")
    local places = { { score = 0 }, { score = 0 }, { score = 0 } }
    local function rank(who, species, score)
      for i = 1, 3 do
        if score >= places[i].score then
          table.insert(places, i, { who = who, species = species, score = score })
          places[4] = nil
          return
        end
      end
    end
    for i, row in ipairs(CONTESTANTS) do
      if state.contestants[i] then
        local catch = row[Rng.Random() % 3 + 1]
        rank(row.name, C.species[catch[1]], math.floor(catch[2] * 29 / 20) + Rng.Random() % 8)
      end
    end
    if state.caught then rank(false, state.caught.species, playerScore(state.caught)) end
    state.places = places
    local place = 0
    for i = 1, 3 do if places[i].who == false then place = i end end
    set(script, "VAR_RESULT", place)
  end)
  ctx.special("BugContest_BufferPlace", function(script, adapters)
    local p = contest().places[get(script, "VAR_0x8004")]
    buffer(script, adapters, 1, p.who or ctx.session().name)
    buffer(script, adapters, 2, p.species and Pokemon.name(p.species) or "")
    buffer(script, adapters, 3, tostring(p.score))
  end)

  -- The held Pokemon back, then the catch (party or PC); VAR_0x8005 how many were held.
  ctx.special("BugContest_ReturnMons", function(script, adapters)
    local session, state = ctx.session(), assert(contest(), "no contest")
    for _, mon in ipairs(state.held) do session.party[#session.party + 1] = mon end
    set(script, "VAR_0x8005", #state.held)
    local result = 0
    if state.caught then
      buffer(script, adapters, 1, speciesName(state.caught))
      if #session.party < 6 then
        session.party[#session.party + 1] = state.caught
        result = 1
      else
        local Storage = require("src.core.game3.storage")
        assert(Storage.depositCaught(session, state.caught), "no room in the PC for the contest's catch")
        result = 2
      end
    end
    takeBalls()
    ctx.state().contest = nil
    ctx.setVar("VAR_BUG_CONTEST", OFF)
    set(script, "VAR_RESULT", result)
  end)

  -- battle_setup.c: a contest battle never whites out; its catch is held for the script.
  local startBattle = BattleBridge.start
  local inContestBattle
  BattleBridge.start = function(game, g, foe, opts)
    if opts and opts.wild and running() then
      opts.noWhiteout = true
      inContestBattle = true
    end
    return startBattle(game, g, foe, opts)
  end
  mod.events:on("battle.ended", function(event)
    local result = event and event.result
    if result == "caught" or result == "catch" then
      recordUnown(event.battle and event.battle.enemy and event.battle.enemy.mon)
    end
    if not inContestBattle then return end
    inContestBattle = false
    local party = ctx.session().party
    if (result == "caught" or result == "catch") and #party > 1 then contest().pending = table.remove(party) end
    local lost = result == "lose" or result == "whiteout" or result == "blackout"
    queue(lost and "BugContest_EventScript_Lost" or "BugContest_EventScript_AfterBattle")
  end)

  -- TryFinishKurtsCheck (celebi.c): KURT has the GS BALL until the player has been
  -- out of Azalea Town (there is no clock for Crystal's day).
  local function finishKurtsCheck()
    if Space.store and ctx.var("VAR_CELEBI_SCENE") == 2 and not tostring(ctx.session().map):find("^FR_AZALEA_TOWN") then
      ctx.setVar("VAR_CELEBI_SCENE", 3)
    end
  end

  ctx.onFrame(function()
    finishKurtsCheck()
    if flying and Space.vm and not Space.vm:isRunning() then celebiAway() end
    if not (Field.running and Space.active and Space.vm) or Space.vm:isRunning() or Field.locked or Player.moving
        or require("src.core.game3.runtime").uiBusy() then
      return
    end
    local name = queued
    if not name and running() and clock() >= contest().endTime then name = "BugContest_EventScript_TimesUp" end
    if not name then return end
    queued = nil
    assert(Space.startScript(name), "no script " .. name)
  end)

  -- start_menu.c: during the contest RETIRE instead of SAVE; party_menu.c: no FLY or TELEPORT out of it.
  mod.hooks:wrap("ui.start_menu.items", function(next, g, items)
    items = next(g, items)
    if not running() then return items end
    for i = #items, 1, -1 do if items[i].id == "save" then table.remove(items, i) end end
    table.insert(items, 1, { id = "tbd_retire", label = "RETIRE", onSelect = function()
      require("src.ui.game3.start_menu").close()
      queue("BugContest_EventScript_QuitPrompt")
    end })
    return items
  end)
  for _, move in ipairs({ "FLY", "TELEPORT" }) do
    local id = FieldMoves.MOVES[move]
    local use = assert(FieldMoves.MENU_HANDLERS[id])
    FieldMoves.MENU_HANDLERS[id] = function(context)
      if running() then return { ok = false, text = FieldMoves.TEXT.CANT_USE_HERE } end
      return use(context)
    end
  end
end
