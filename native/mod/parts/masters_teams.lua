-- The Masters League's battle rules: game/src/masters_league.c
-- (GetPartyTrainer, StrengthenMastersLeagueParty) and the prize money of a
-- powered-up Kanto trainer (battle_script_commands.c Cmd_getmoneyreward). The
-- script specials are parts/masters.lua's.
--
-- Hooked where every trainer battle gets its party, Trainers.foeFromId.
-- Not ported: vs_seeker.c's level boost for JOHTO's rematch teams.
return function(mod, ctx)
  local Trainers = require("src.core.game3.scripting.trainers")
  local Prize = require("src.core.game3.battle.prize")
  local Pokemon = require("src.core.game3.pokemon")
  local C = ctx.C

  local KANTO_TRAINER_IV, KANTO_LEVEL_SPREAD = 10, 3
  local MASTERS_EV = 85 -- MAX_TOTAL_EVS / NUM_STATS

  -- sFullEvTrainers
  local fullEvs = {}
  local function full(name) fullEvs[assert(C.trainers["TRAINER_" .. name], name)] = true end
  for _, n in ipairs({ "BROCK", "MISTY", "LT_SURGE", "ERIKA", "KOGA", "SABRINA", "BLAINE", "GIOVANNI" }) do
    full("LEADER_" .. n .. "_MASTERS")
  end
  for _, s in ipairs({ "TOTODILE", "CHIKORITA", "CYNDAQUIL" }) do full("GOLD_MASTERS_" .. s) end
  for _, s in ipairs({ "BULBASAUR", "SQUIRTLE", "CHARMANDER" }) do
    full("BRENDAN_MASTERS_" .. s)
    full("MAY_MASTERS_" .. s)
    full("BRENDAN_MT_SILVER_" .. s)
    full("MAY_MT_SILVER_" .. s)
    full("BLUE_MT_SILVER_" .. s)
  end
  for _, s in ipairs({ "SWAMPERT", "SCEPTILE", "BLAZIKEN" }) do full("SILVER_MT_SILVER_" .. s) end
  full("LEAF_MT_MOON")
  full("LEAF_DARK_CAVE")
  for _, n in ipairs({ "LORELEI", "BRUNO", "AGATHA", "LANCE" }) do full("ELITE_FOUR_" .. n .. "_MASTERS") end
  full("CHAMPION_GOLD")
  local LANCE = C.trainers.TRAINER_ELITE_FOUR_LANCE_MASTERS
  local RAYQUAZA = ctx.species("RAYQUAZA")

  -- GetPartyTrainer: KAZ and TORU carry BLUE's teams as the player met them.
  local byStarter = {}
  for _, n in ipairs({ "KAZ", "TORU" }) do
    local base = assert(C.trainers["TRAINER_COOLTRAINER_" .. n], n)
    byStarter[base] = { [0] = base, C.trainers["TRAINER_COOLTRAINER_" .. n .. "_SQUIRTLE"],
      C.trainers["TRAINER_COOLTRAINER_" .. n .. "_CHARMANDER"] }
  end
  local function partyTrainer(id)
    return byStarter[id] and byStarter[id][ctx.var("VAR_STARTER_MON")] or id
  end

  -- IsPoweredUpKantoTrainer: the level of their strongest, or nil.
  local function poweredLevel(id)
    if ctx.var("VAR_MASTERS_LEAGUE") < 2 or id >= C.trainers.MAX_TRAINERS_COUNT then return nil end
    local level = ctx.exports.kantoLevel(id)
    return level ~= 0 and level or nil
  end

  local function lastStage(species, personality)
    while true do
      local rows = Pokemon.evolutions(species)
      if #rows == 0 then return species end
      species = rows[math.floor(personality / 256) % #rows + 1].target
    end
  end

  local function topLevel(party)
    local top = 0
    for _, m in ipairs(party) do top = math.max(top, m.level) end
    return top
  end
  local function grownLevel(level, mon, top)
    return level - math.min(top - mon.level, KANTO_LEVEL_SPREAD)
  end

  local function strengthen(party, id)
    if fullEvs[id] then
      for _, m in ipairs(party) do
        if id == LANCE and m.species == RAYQUAZA then
          -- MakeTrainerMonShiny: an OT id that makes its personality shiny
          local p = m.personality
          m.otId, m.otSecretId = bit.bxor(math.floor(p / 65536) % 65536, p % 65536), 0
          m.iv, m.ivs = 31, { hp = 31, atk = 31, def = 31, spa = 31, spd = 31, spe = 31 }
        end
        m.evs = { hp = MASTERS_EV, atk = MASTERS_EV, def = MASTERS_EV, spa = MASTERS_EV, spd = MASTERS_EV, spe = MASTERS_EV }
      end
      return true
    end
    local level = poweredLevel(id)
    if not level then return false end
    local top, iv = topLevel(party), KANTO_TRAINER_IV
    for _, m in ipairs(party) do
      m.level = grownLevel(level, m, top)
      m.species = lastStage(m.species, m.personality)
      m.iv, m.rawIv = iv, nil
      m.ivs = { hp = iv, atk = iv, def = iv, spa = iv, spd = iv, spe = iv }
      -- CreateMon: the moves of its level, nothing held
      m.moves, m.heldItem = nil, nil
    end
    return true
  end

  local foeFromId = Trainers.foeFromId
  Trainers.foeFromId = function(trainerId)
    local foe = foeFromId(trainerId)
    if not foe then return foe end
    local id = tonumber(trainerId)
    local from = partyTrainer(id)
    if from ~= id then
      foe.party = assert(foeFromId(from), "no party for trainer " .. from).party
      for _, m in ipairs(foe.party) do m.trainerId = id end
    end
    if not strengthen(foe.party, from) and from == id then return foe end
    local lead = foe.party[1]
    for _, key in ipairs({ "species", "level", "rawIv", "iv", "ivs", "evs", "heldItem", "moves", "personality",
      "otId", "otSecretId" }) do
      foe[key] = lead[key]
    end
    return foe
  end

  -- The prize follows the new level of their last Pokemon.
  local award = Prize.awardTrainerWin
  Prize.awardTrainerWin = function(session, trainerId, opts)
    local id = tonumber(trainerId)
    local level = id and poweredLevel(id)
    if level then
      local party = assert(foeFromId(id), "no trainer " .. id).party
      local copy = {}
      for k, v in pairs(opts or {}) do copy[k] = v end
      copy.lastLevel = grownLevel(level, party[#party], topLevel(party))
      opts = copy
    end
    return award(session, trainerId, opts)
  end
end
