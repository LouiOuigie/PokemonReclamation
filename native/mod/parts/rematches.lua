-- The VS SEEKER as the ROM hack has it: game/src/vs_seeker.c (sRematches with
-- JOHTO's trainers, IsJohtoRematch, IsRematchTierUnlocked,
-- GetJohtoRematchLevelBoost), item_use.c (where it works) and battle_main.c
-- (StrengthenRematchParty). The engine's VS Seeker is FireRed's and does the
-- rest; it has FireRed's table written into it, so the hack's is read from the
-- ROM, by symbol, over it.
return function(mod, ctx)
  local VsSeeker = require("src.core.game3.vs_seeker")
  local Data = require("src.core.game3.vs_seeker_data")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Trainers = require("src.core.game3.scripting.trainers")
  local Evolution = require("src.core.game3.evolution")
  local Catalog = require("src.import.gba.map_catalog")
  local Symbols = require("src.import.gba.tbd_symbols")
  local C = ctx.C

  local rom = Symbols.rom()
  local function u16(off)
    local a, b = rom:byte(off + 1, off + 2)
    return a + b * 256
  end

  -- struct RematchData: u16 trainerIdxs[6], mapGroup, mapNum
  local ROW_BYTES = 16
  local groups = Symbols.groups()
  local johtoGroup = {}
  for gi, group in pairs(groups.groups) do
    if group.name == "gMapGroup_JohtoTowns" or group.name == "gMapGroup_JohtoRoutes" then johtoGroup[gi] = true end
  end

  local table_ = assert(Symbols.off("sRematches"), "no sRematches in the ROM")
  local rows, byBase, byAny, johto = {}, {}, {}, {}
  for i = 1, math.floor(Symbols.span("sRematches") / ROW_BYTES) do
    local at = table_ + (i - 1) * ROW_BYTES
    local row = {}
    for j = 1, Data.MAX_REMATCH_PARTIES do
      local id = u16(at + (j - 1) * 2)
      if id == Data.TRAINER_NONE then break end
      row[j] = id
      if id ~= Data.SKIP and not byAny[id] then byAny[id] = i end
    end
    assert(row[1], "empty row " .. i .. " in sRematches")
    rows[i], byBase[row[1]] = row, byBase[row[1]] or i
    johto[i] = johtoGroup[u16(at + 12)] or false
  end
  -- The engine holds the module table: fill it, do not replace it.
  Data.REMATCHES, Data.byBase, Data.byAny = rows, byBase, byAny

  ---------------------------------------------------------------- tiers

  -- Kanto's trainers keep FireRed's rule, which is the engine's.
  local JOHTO_TIERS = { "FLAG_GOT_VS_SEEKER", "FLAG_JOHTO_BADGE04_GET", "FLAG_JOHTO_BADGE06_GET", "FLAG_JOHTO_BADGE08_GET" }

  local rematchTrainerId = VsSeeker.rematchTrainerId
  VsSeeker.rematchTrainerId = function(trainerId, st)
    local j, i = VsSeeker.nextAvailable(trainerId, st)
    if j == 0 or not johto[i] then return rematchTrainerId(trainerId, st) end
    local row = rows[i]
    local flag = JOHTO_TIERS[j] -- none for a sixth team, which no JOHTO trainer has
    if not (flag and ctx.flag(flag)) then
      -- GetRematchTrainerIdGivenGameState: the team before it
      repeat j = j - 1 until j == 0 or row[j + 1] ~= Data.SKIP
    end
    return row[j + 1]
  end

  ---------------------------------------------------------------- where it works

  -- Everywhere but a Gym and the four maps FireRed's engine already names (the
  -- hack dropped FireRed's "outdoors only").
  local gymMaps = {}
  local gyms = assert(Symbols.off("sVsSeekerGymMaps"), "no sVsSeekerGymMaps in the ROM")
  for i = 0, math.floor(Symbols.span("sVsSeekerGymMaps") / 2) - 1 do
    local map = u16(gyms + i * 2)
    if map ~= 0 then -- padding
      local name = assert(groups.groups[math.floor(map / 256)].maps[map % 256 + 1], "no map " .. map)
      gymMaps[Catalog.pretToEngine(name)] = true
    end
  end
  VsSeeker.canUseHere = function(session)
    local map = session and session.map
    if gymMaps[map] then return false end
    for _, name in ipairs(VsSeeker.EXCLUDED_PRET_MAPS) do
      if map == Catalog.pretToEngine(name) then return false end
    end
    return true
  end

  ---------------------------------------------------------------- the stronger team

  local TOP_BY_BADGES = { [0] = 0, 10, 17, 20, 25, 36, 38, 41, 49 }

  local function targetLevel()
    if not ctx.flag("FLAG_BEAT_JOHTO_LEAGUE") then
      local badges = 0
      for i = 0, 7 do
        if Flags.getFlag(Space.store, nil, C.flags.FLAG_JOHTO_BADGE01_GET + i) then badges = badges + 1 end
      end
      return TOP_BY_BADGES[badges]
    end
    if ctx.flag("FLAG_LOCKOUT_ACTIVE") then return 56 end
    local masters = ctx.var("VAR_MASTERS_LEAGUE")
    if masters >= 6 then return 90 end
    if masters >= 4 then return 84 end
    if ctx.exports.beatenMastersLeaders() == 8 then return 78 end
    return 65
  end

  -- GetJohtoRematchLevelBoost
  local function levelBoost(id, i, top)
    local boost = rows[i][1] == id and 2 or 0 -- the first team again
    return math.max(boost, targetLevel() - top)
  end

  -- StrengthenRematchParty. The C knows it is a rematch from the battle's mode;
  -- here, a trainer of the table who has been beaten can only be fought again.
  -- A team with its own moves keeps them; the others have none written and get
  -- those of their new level.
  local function strengthen(foe, id)
    local i = byAny[id]
    if not (i and johto[i] and Flags.isTrainerDefeated(Space.store, rows[i][1])) then return false end
    local top = 0
    for _, m in ipairs(foe.party) do top = math.max(top, m.level) end
    local boost = levelBoost(id, i, top)
    if boost == 0 then return false end
    for _, m in ipairs(foe.party) do
      m.level = m.level + boost
      -- No Johto team has a TYROGUE, the one species whose evolution would need
      -- the stats a team that is not yet in the battle does not have.
      while true do
        local species = Evolution.targetSpecies(m, Evolution.EVO_MODE_NORMAL)
        if species == 0 then break end
        m.species = species
      end
    end
    return true
  end

  local foeFromId = Trainers.foeFromId
  Trainers.foeFromId = function(trainerId)
    local foe = foeFromId(trainerId)
    if not foe or not strengthen(foe, tonumber(trainerId)) then return foe end
    local lead = foe.party[1]
    foe.species, foe.level = lead.species, lead.level
    return foe
  end

  ctx.exports.rematches = { rows = rows, johto = johto, byAny = byAny }
end
