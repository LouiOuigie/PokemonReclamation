-- scene: rematches (the VS SEEKER on JOHTO's ROUTE 30, and FireRed's rule on Kanto's ROUTE 3)
-- Start: scenario violetcity (no badge). Covers: JOEY beaten as he spots the player;
-- the VS SEEKER charged by 100 steps and used from SELECT; who puts up a hand; MIKEY's and
-- JOEY's rematches with 2 badges, with 6, and after the JOHTO League, before and after
-- the Reclamation (species, levels, IVs, EVs, moves, HP and prize against game/src's rule);
-- YOUNGSTER BEN keeping his own team and FireRed's flags; where the VS SEEKER works.
-- Shortened: every battle (foes at 1 HP); MIKEY's and BEN's first battles are set as won;
-- the player's first POKeMON is put at level 100 (no moves to learn); badges, League flags and, after the first time, the battery are set rather than earned.
-- Run: tools/native.py run scene_rematches    pictures: tools/native.py sheet .tbd/native/scene_rematches
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_rematches")
  local Map = require("src.core.game3.map")
  local Battle = require("src.core.game3.battle")
  local Objects = require("src.core.game3.objects")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Party = require("src.core.game3.party")
  local Bag = require("src.core.game3.bag")
  local Pokemon = require("src.core.game3.pokemon")
  local Message = require("src.ui.game3.message")
  local VsSeeker = require("src.core.game3.vs_seeker")
  local Data = require("src.core.game3.vs_seeker_data")
  if not L.startScenario("violetcity") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  -- At level 100 nothing is gained from the battles: no new moves to be asked about.
  local lead = L.session().party[1]
  lead.level = 100
  lead.exp = require("src.core.game3.summary_data").expForLevel(lead.growthRate, 100)
  Pokemon.applyStats(lead)
  local shots = 0
  local function shot(name) shots = shots + 1; L.shot(("%02d-%s.png"):format(shots, name)) end
  local function session() return L.session() end
  local function seeker() return VsSeeker.state(session()) end
  local function T(name) return (assert(C.trainers["TRAINER_" .. name], name)) end
  local function beaten(name) return Flags.isTrainerDefeated(Space.store, T(name)) end
  local function flag(name, on) Flags.setFlag(Space.store, nil, assert(C.flags[name], name), on ~= false) end

  local function onMap(map)
    assert(game.data.maps[map], "no map " .. map)
    return map
  end
  local function load(map, x, y, facing)
    onMap(map)
    Party.healAll(session().party)
    Map.load(nil, game, map, { x = x, y = y, facing = facing or "up" })
    L.wait(60)
    L.repel()
  end

  local function ids(list)
    local out = {}
    for _, mv in ipairs(list or {}) do
      local id = tonumber(type(mv) == "table" and mv.id or mv) or 0
      if id ~= 0 then out[#out + 1] = id end
    end
    return table.concat(out, ",")
  end

  -- The team in the battle that is on against the source team raised by `boost`
  -- levels, `species` the grown-up names. Returns the prize, from the source's levels.
  local function checkFoes(name, boost, species, tag)
    local mons, value = L.sourceTeam("TRAINER_" .. name)
    local foes = Battle.getState().foeParty
    local wrong, got = {}, {}
    local function fact(ok, what) if not ok then wrong[#wrong + 1] = what end end
    fact(#foes == #mons, ("%d Pokemon, not %d"):format(#foes, #mons))
    for i, m in ipairs(mons) do
      local foe = foes[i]
      if not foe then break end
      local want = C.species["SPECIES_" .. (species[i] or m.species:sub(9))]
      local level, iv = m.level + boost, math.floor(m.iv * 31 / 255)
      local at = "#" .. i .. " "
      fact(foe.species == want, at .. "is " .. tostring(Pokemon.name(foe.species)) .. " not " .. tostring(species[i]))
      fact(foe.level == level, at .. "level " .. tostring(foe.level) .. " not " .. level)
      for _, k in ipairs({ "hp", "atk", "def", "spe", "spa", "spd" }) do
        fact(foe.ivs[k] == iv and (foe.evs and foe.evs[k] or 0) == 0, at .. "IV/EV " .. k)
      end
      local moves = m.moves or Pokemon.movesAtLevel(want, level)
      fact(ids(foe.moves) == ids(moves), at .. "moves " .. ids(foe.moves) .. " not " .. ids(moves))
      local hp = math.floor((2 * Pokemon.stats(foe.species).hp + iv) * level / 100) + level + 10
      fact(foe.maxHp == hp, at .. "max HP " .. tostring(foe.maxHp) .. " not " .. hp)
      local names = {}
      for _, mv in ipairs(foe.moves) do
        local id = tonumber(type(mv) == "table" and mv.id or mv) or 0
        if id ~= 0 then names[#names + 1] = Pokemon.moveName and Pokemon.moveName(id) or tostring(id) end
      end
      got[#got + 1] = ("%s Lv%d (%s)"):format(tostring(Pokemon.name(foe.species)), foe.level, table.concat(names, ", "))
    end
    L.note(tag .. ": " .. table.concat(got, "; "))
    L.check(#wrong == 0, tag .. ": " .. name .. " raised by " .. boost .. (#wrong > 0 and ": " .. table.concat(wrong, "; ") or ""))
    return 4 * mons[#mons].level * value
  end

  -- Win a battle that is about to open, checking the foes at the first command.
  local function fight(name, boost, species, tag)
    local money = session().money
    if not L.check(L.through(function() return Battle.isActive() end, "a", 3000, true), tag .. ": the battle opens") then
      return false
    end
    local prize
    L.winBattle(function()
      shot(tag .. "-battle")
      prize = checkFoes(name, boost, species, tag)
    end)
    L.through(function() return not L.event() end, "a", 6000)
    L.settle()
    L.check(prize and session().money - money == prize,
      tag .. ": the prize is " .. tostring(prize) .. ", got " .. tostring(session().money - money))
    Party.healAll(session().party)
    return true
  end

  -- The bubble over each trainer: "!!" (the emoticons sheet's frames 3-5) for those who
  -- want a rematch, "X" (6-8) for those who do not (trainer_see.c's frame table).
  local FieldEffects = require("src.core.game3.field_effects")
  local function bubbles(tag)
    local wrong = {}
    for _, anim in ipairs(FieldEffects._anims) do
      local lid = anim.kind == "emote" and anim.targetObj and anim.targetObj.localId
      if lid and anim.baseFrame ~= 0 then -- 0: "!", not yet fought
        local want = (seeker().rematches[lid] or 0) ~= 0 and 3 or 6
        if anim.baseFrame ~= want then wrong[#wrong + 1] = "local id " .. lid .. " has " .. anim.baseFrame end
      end
    end
    L.check(#wrong == 0, tag .. ": !! over who takes it up, X over who does not " .. table.concat(wrong, "; "))
  end

  -- SELECT with the VS SEEKER registered; returns whether anyone took it up.
  local function useSeeker(tag)
    session().registeredItem = VsSeeker.ITEM_VS_SEEKER
    L.tap("select")
    local pictured
    for _ = 1, 600 do
      if seeker().steps == 0 and not pictured then
        L.wait(20)
        shot(tag .. "-response")
        bubbles(tag)
        pictured = true
      end
      if pictured then L.wait(20); break end
      L.wait(1)
    end
    shot(tag .. "-after")
    for _ = 1, 900 do
      if Message.isOpen() and not Message.isTyping() then L.tap("a") end
      if not L.event() and not Message.isOpen() then break end
      L.wait(1)
    end
    L.settle()
    return pictured
  end

  -- The hand is raised 7 times in 10: use it until both of `want` have (or give up).
  local function seek(tag, map, x, y, want)
    for try = 1, 8 do
      load(map, x, y)
      -- MapResetTrainerRematches comes with a change of map, and this may be the same one.
      seeker().rematches = {}
      seeker().steps = VsSeeker.MAX_CHARGE
      useSeeker(tag .. (try > 1 and ("-again" .. try) or ""))
      local all = true
      for _, lid in ipairs(want) do all = all and (seeker().rematches[lid] or 0) ~= 0 end
      if all then return L.check(true, tag .. ": they want a rematch (try " .. try .. ")") end
    end
    return L.check(false, tag .. ": nobody took up the VS SEEKER in 8 tries")
  end

  local JOEY, MIKEY, BEN = 1, 2, 9 -- local ids
  ---------------------------------------------------------------- the table is the hack's
  local rows = ctx.exports.rematches.rows
  L.note(("rematch table: %d rows, %d of them JOHTO's"):format(#rows, (function()
    local n = 0
    for i = 1, #rows do if ctx.exports.rematches.johto[i] then n = n + 1 end end
    return n
  end)()))
  local joeyRow = rows[Data.byBase[T("YOUNGSTER_JOEY_ROUTE30")] or 0]
  L.check(joeyRow and joeyRow[2] == T("YOUNGSTER_JOEY_ROUTE30_2") and joeyRow[5] == T("YOUNGSTER_JOEY_ROUTE30_5"),
    "JOEY's five teams are in the table")

  ---------------------------------------------------------------- JOEY beaten
  load("FR_ROUTE_30", 7, 29, "up")
  shot("route30")
  L.step("up")
  fight("YOUNGSTER_JOEY_ROUTE30", 0, {}, "joey-first")
  L.check(beaten("YOUNGSTER_JOEY_ROUTE30"), "joey is beaten")
  Flags.setTrainerDefeated(Space.store, T("YOUNGSTER_MIKEY"), true)

  ---------------------------------------------------------------- charged by walking
  Bag.add(session().bag, C.items.ITEM_VS_SEEKER, 1)
  flag("FLAG_GOT_VS_SEEKER")
  flag("FLAG_JOHTO_BADGE01_GET")
  flag("FLAG_JOHTO_BADGE02_GET")
  load("FR_ROUTE_30", 7, 29, "down")
  session().registeredItem = VsSeeker.ITEM_VS_SEEKER
  L.tap("select")
  L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 900, true)
  shot("not-charged")
  L.through(function() return not L.event() end, "a", 900)
  L.settle()
  local down = true
  for _ = 1, 260 do
    if seeker().steps >= VsSeeker.MAX_CHARGE then break end
    L.repel()
    if not L.step(down and "down" or "up") then L.wait(8) end
    down = not down
  end
  L.check(seeker().steps == VsSeeker.MAX_CHARGE, "100 steps charge it: " .. seeker().steps)

  ---------------------------------------------------------------- 2 badges (target 17)
  load("FR_ROUTE_30", 5, 26)
  local used = useSeeker("2badges")
  L.check(used, "the VS SEEKER was used")
  if (seeker().rematches[JOEY] or 0) == 0 or (seeker().rematches[MIKEY] or 0) == 0 then
    seek("2badges-retry", "FR_ROUTE_30", 5, 26, { JOEY, MIKEY })
  end
  -- Talking: MIKEY from below, JOEY from his right.
  local function rematch(x, y, facing, name, boost, species, tag)
    load("FR_ROUTE_30", x, y, facing) -- the same map: the rematches are not reset
    shot(tag .. "-before")
    L.tap("a")
    return fight(name, boost, species, tag)
  end
  -- MIKEY's first team again: PIDGEY 4 and RATTATA 6 up to 17.
  rematch(7, 24, "up", "YOUNGSTER_MIKEY", 11, {}, "2badges-mikey")
  -- JOEY's second team is 24 already, above the 17 of two badges.
  rematch(7, 28, "left", "YOUNGSTER_JOEY_ROUTE30_2", 0, {}, "2badges-joey")

  ---------------------------------------------------------------- 6 badges (target 38)
  for i = 3, 6 do flag(("FLAG_JOHTO_BADGE%02d_GET"):format(i)) end
  seek("6badges", "FR_ROUTE_30", 5, 26, { JOEY, MIKEY })
  rematch(7, 24, "up", "YOUNGSTER_MIKEY", 32, { "PIDGEOT", "RATICATE" }, "6badges-mikey")
  -- JOEY's third team, with its own moves: 32 up to 38.
  rematch(7, 28, "left", "YOUNGSTER_JOEY_ROUTE30_3", 6, {}, "6badges-joey")

  ---------------------------------------------------------------- the JOHTO League
  flag("FLAG_JOHTO_BADGE07_GET")
  flag("FLAG_JOHTO_BADGE08_GET")
  flag("FLAG_BEAT_JOHTO_LEAGUE")
  flag("FLAG_LOCKOUT_ACTIVE") -- before the Reclamation: 56
  seek("league", "FR_ROUTE_30", 5, 26, { JOEY, MIKEY })
  rematch(7, 24, "up", "YOUNGSTER_MIKEY", 50, { "PIDGEOT", "RATICATE" }, "league-mikey")
  flag("FLAG_LOCKOUT_ACTIVE", false) -- the Reclamation won: 65
  seek("reclaimed", "FR_ROUTE_30", 5, 26, { JOEY, MIKEY })
  -- JOEY's fourth team: 42 up to 65.
  rematch(7, 28, "left", "YOUNGSTER_JOEY_ROUTE30_4", 23, {}, "reclaimed-joey")

  -- The other steps of GetJohtoRematchLevelBoost, on the team the battle would get.
  local Trainers = require("src.core.game3.scripting.trainers")
  local function top() return Trainers.foeFromId(T("YOUNGSTER_MIKEY")).party[2].level end
  local masters = C.vars.VAR_MASTERS_LEAGUE
  local function at(value) Flags.setVar(Space.store, nil, masters, value); return top() end
  local seen = { at(0), at(4), at(6) }
  for _, id in ipairs({ "BROCK", "MISTY", "LT_SURGE", "ERIKA", "KOGA", "SABRINA", "BLAINE", "GIOVANNI" }) do
    Flags.setTrainerDefeated(Space.store, T("LEADER_" .. id .. "_MASTERS"), true)
  end
  table.insert(seen, at(3))
  Flags.setVar(Space.store, nil, masters, 0)
  L.check(table.concat(seen, ",") == "65,84,90,78", "League, GOLD beaten, after BLUE, eight Leaders: " .. table.concat(seen, ","))

  ---------------------------------------------------------------- Kanto's rule
  Flags.setTrainerDefeated(Space.store, T("YOUNGSTER_BEN"), true)
  seek("kanto", "FR_ROUTE_3", 17, 6, { BEN })
  load("FR_ROUTE_3", 17, 5, "up")
  L.tap("a")
  -- BEN's second team as the source has it, although JOHTO is all beaten.
  fight("YOUNGSTER_BEN_2", 0, {}, "kanto-ben")
  -- His next team waits for FUCHSIA CITY (a Kanto flag), not for a JOHTO badge.
  local ben = T("YOUNGSTER_BEN")
  flag("FLAG_WORLD_MAP_FUCHSIA_CITY", false)
  local early = VsSeeker.rematchTrainerId(ben, Space.store)
  flag("FLAG_WORLD_MAP_FUCHSIA_CITY")
  local late = VsSeeker.rematchTrainerId(ben, Space.store)
  L.check(early == T("YOUNGSTER_BEN_2") and late == T("YOUNGSTER_BEN_3"),
    ("BEN's third team needs FUCHSIA: %s then %s"):format(early, late))

  ---------------------------------------------------------------- where it works
  local function here(map) return VsSeeker.canUseHere({ map = onMap(map) }) end
  L.check(here("FR_ROUTE_30") and here("FR_VIOLET_CITY_SPROUT_TOWER_1F") and here("FR_VIOLET_CITY_POKEMON_CENTER_1F"),
    "it works outdoors and indoors")
  L.check(not here("FR_VIOLET_CITY_GYM") and not here("FR_PEWTER_CITY_GYM") and not here("FR_BLACKTHORN_GYM_2F")
    and not here("FR_VIRIDIAN_FOREST"), "not in a Gym, nor in VIRIDIAN FOREST")
  load("FR_VIOLET_CITY_GYM", 4, 14)
  session().registeredItem = VsSeeker.ITEM_VS_SEEKER
  L.tap("select")
  L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 900, true)
  shot("gym-refused")
  L.through(function() return not L.event() end, "a", 900)

  L.finish()
end
