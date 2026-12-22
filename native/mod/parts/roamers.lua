-- The roaming beasts: game/src/roamer.c. RAIKOU and ENTEI roam Johto's routes,
-- each on its own, at level 50. The engine has FireRed's one Kanto roamer, so
-- its Roamer functions are replaced here; `session.roamer` stays the engine's
-- handle on "the beast this is about" (the one in the current or last battle,
-- else any that is left), and both live in the mod's saved state.
--   specials  InitRoamer (replaces FireRed's), IsRoamerActive, HasCaughtLegendaryBeasts
return function(mod, ctx)
  local Roamer = require("src.core.game3.roamer")
  local Rng = require("src.core.game3.rng")
  local Pokemon = require("src.core.game3.pokemon")
  local Dex = require("src.core.game3.dex")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local MapCatalog = require("src.import.gba.map_catalog")
  local FireRedRules = require("src.core.game3.profiles.firered_rules")
  local C = ctx.C

  local LEVEL = 50
  local SPECIES = { "SPECIES_RAIKOU", "SPECIES_ENTEI" } -- ROAMER_RAIKOU = 0, ROAMER_ENTEI = 1
  local START = { "Route42", "Route37" } -- Crystal's
  -- sRoamerLocations: a route, then the routes next to it.
  local LOCATIONS = {
    { 29, 30, 46 }, { 30, 29, 31 }, { 31, 30, 32, 36 }, { 32, 36, 31, 33 }, { 33, 32, 34 }, { 34, 33, 35 },
    { 35, 34, 36 }, { 36, 35, 31, 32, 37 }, { 37, 36, 38, 42 }, { 38, 37, 39, 42 }, { 39, 38, 38 },
    { 42, 43, 37, 38 }, { 43, 42, 42 }, { 46, 29, 29 },
  }
  local sets
  local function routes()
    if not sets then
      sets = {}
      for i, row in ipairs(LOCATIONS) do
        sets[i] = {}
        for k, n in ipairs(row) do sets[i][k] = assert(MapCatalog.pretToEngine("Route" .. n), "no Route" .. n) end
      end
    end
    return sets
  end

  local history = {} -- the player's last three maps (sLocationHistory)

  local function beasts() return ctx.state().roamers end

  -- session.roamer: the encounter's beast if it is still there, else any other.
  local function sync(session)
    local all = beasts()
    if not (session and all) then return end
    local at = ctx.state().roamerAt or 1
    if not all[at].active then at = 3 - at end
    ctx.state().roamerAt = at
    session.roamer = all[at]
    return all
  end

  local function jump(r)
    local list = routes()
    local mapId
    repeat mapId = list[(Rng.Random() % #list) + 1][1] until mapId ~= r.map
    r.map = mapId
  end

  -- InitRoamer: once; the Burned Tower lets the beasts loose.
  local function init()
    local session = ctx.session()
    if beasts() then return end
    local all = {}
    for i, name in ipairs(SPECIES) do
      local species = C.species[name]
      local personality = Rng.Random32()
      local iv1, iv2 = Rng.Random(), Rng.Random()
      local ivs = { hp = iv1 % 32, atk = math.floor(iv1 / 32) % 32, def = math.floor(iv1 / 1024) % 32,
        spe = iv2 % 32, spa = math.floor(iv2 / 32) % 32, spd = math.floor(iv2 / 1024) % 32 }
      all[i] = { active = true, species = species, level = LEVEL, status = 0, ivs = ivs, personality = personality,
        hp = Pokemon.calcStats(species, LEVEL, ivs, {}, personality).maxHp,
        map = assert(MapCatalog.pretToEngine(START[i])) }
    end
    ctx.state().roamers, ctx.state().roamerAt = all, 1
    sync(session)
  end

  Roamer.init = function() init() return true end

  -- The player changed maps: both beasts run (RoamerMove on a connection, a jump
  -- to any route after a warp).
  Roamer.move = function(session, reason, mapId)
    local all = sync(session)
    if not all then return end
    history[3], history[2], history[1] = history[2], history[1], mapId
    for _, r in ipairs(all) do
      if r.active then
        local set
        if reason == "connection" or reason == "map_transition" then
          if Rng.Random() % 16 ~= 0 then
            for _, row in ipairs(routes()) do if row[1] == r.map then set = row end end
          end
        end
        if set then
          local choices = {}
          for k = 2, #set do if set[k] ~= history[3] then choices[#choices + 1] = set[k] end end
          r.map = #choices > 0 and choices[(Rng.Random() % #choices) + 1] or set[2]
        else
          jump(r)
        end
      end
    end
  end

  -- UpdateRoamerHPStatus ends with this, for the beast that was met.
  Roamer.moveToOtherSet = function(session)
    local r = session and session.roamer
    if r and r.active and beasts() then jump(r) end
  end

  -- Loading a save: each goes to a random route (where each roams is not saved).
  Roamer.onContinue = function(session)
    local all = sync(session)
    if not all then return end
    history = {}
    for _, r in ipairs(all) do if r.active then jump(r) end end
  end

  -- TryStartRoamerEncounter: a quarter of the encounters on a route where a beast is.
  Roamer.tryEncounter = function(session, mapId)
    local all = beasts()
    if not all then return nil end
    local start = Rng.Random() % 2
    if Rng.Random() % 4 ~= 0 then return nil end
    for i = 0, 1 do
      local at = (start + i) % 2 + 1
      if all[at].active and all[at].map == mapId then
        ctx.state().roamerAt = at
        session.roamer = all[at]
        return Roamer.instance(session)
      end
    end
  end

  -- FireRed gives a save without a roamer its Kanto beast on loading; the ROM
  -- hack does not.
  FireRedRules.repairRoamer = function() end

  ctx.special("InitRoamer", init)
  -- VAR_0x8004 is ROAMER_RAIKOU or ROAMER_ENTEI: FALSE once caught or knocked out.
  ctx.special("IsRoamerActive", function(script)
    local at = (tonumber(Flags.getVar(Space.store, script, C.vars.VAR_0x8004)) or 0) + 1
    local all = beasts()
    return (all and all[at].active) and 1 or 0
  end)
  ctx.special("HasCaughtLegendaryBeasts", function()
    local dex = ctx.session().dex
    for _, name in ipairs({ "SPECIES_RAIKOU", "SPECIES_ENTEI", "SPECIES_SUICUNE" }) do
      if not Dex.isCaught(dex, C.species[name]) then return 0 end
    end
    return 1
  end)

  ctx.exports.roamers = beasts
end
