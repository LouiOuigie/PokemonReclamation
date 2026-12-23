-- Team Rocket's arc in Johto: what the Lake of Rage, the Mahogany hideout, the
-- Radio Tower takeover, Goldenrod's Underground and the Whirl Islands need from
-- the ROM hack's C.
--   field_specials.c   MakeScriptedWildMonShiny (the RED GYARADOS)
--   field_effect.c     NpcFlyAway (Lance leaves the Lake; also Pallet Town's)
--   field_specials.c   the Underground's switches and shutters
--   fldeff_whirlpool.c WHIRLPOOL on the field (the way to the Whirl Islands)
--   overworld.c        GetLocationMusic (the souvenir shop and the Radio Tower under Team Rocket)
return function(mod, ctx)
  local Encounters = require("src.core.game3.encounters")
  local Pokemon = require("src.core.game3.pokemon")
  local Objects = require("src.core.game3.objects")
  local Player = require("src.core.game3.player")
  local FieldEffects = require("src.core.game3.field_effects")
  local ShowMon = require("src.core.game3.field_move_show_mon")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local C = ctx.C

  -- A script's own variables (VAR_0x8004, VAR_RESULT...) live in the running script.
  local function scriptVar(script, name) return tonumber(Flags.getVar(Space.store, script, C.vars[name])) or 0 end
  local function setScriptVar(script, name, value) Flags.setVar(Space.store, script, C.vars[name], value) end

  ---------------------------------------------------------------- the RED GYARADOS

  -- MakeScriptedWildMonShiny: called after setwildbattle; the wild Pokemon gets a
  -- personality whose shiny value for the player's trainer ids is 0.
  ctx.special("MakeScriptedWildMonShiny", function()
    local wild = assert(Encounters._pendingWild, "MakeScriptedWildMonShiny without setwildbattle")
    local session = ctx.session()
    local lo = love.math.random(0, 0xFFFF)
    local hi = bit.bxor(lo, bit.band(session.trainerId, 0xFFFF), Pokemon.playerSecretId(session))
    wild.personality = bit.bor(bit.lshift(hi, 16), lo) % 0x100000000
    wild.fixedPersonality = wild.personality
  end)

  ---------------------------------------------------------------- NpcFlyAway

  -- An NPC (local id VAR_0x8004) leaves by Fly as the player does: its Pokemon's
  -- picture (species VAR_0x8005), the bird swooping down to the NPC, the NPC
  -- hopping on, the two flying off. The script waits (waitstate) and then
  -- removes the object.
  ctx.special("NpcFlyAway", function(script)
    local npc = assert(Objects.find(scriptVar(script, "VAR_0x8004")), "NpcFlyAway: nobody with that local id")
    local done = false
    script.stateWait = function() return done end
    local homeX, homeY = npc.px, npc.py
    ShowMon.start({ species = scriptVar(script, "VAR_0x8005"), isShiny = false }, {}, function()
      FieldEffects.startFlyOut(function() done = true end, {
        dx = (npc.cellX - Player.cellX) * 16,
        dy = (npc.cellY - Player.cellY) * 16,
        face = function(direction) npc.facing = direction end,
        offset = function(x, y) npc.px, npc.py = homeX + x, homeY + y end,
        hide = function() npc.invisible = true end,
      })
    end)
  end)

  ---------------------------------------------------------------- the Underground's switch rooms

  -- UndergroundDrawDoors, UndergroundSwitchIsOn and UndergroundFlipSwitch
  -- (field_specials.c): three switches and an emergency switch open and shut
  -- eleven shutters. VAR_UNDERGROUND_SWITCHES holds the switches (bit 3 the
  -- emergency one), VAR_UNDERGROUND_DOORS the open shutters (bit n-1: shutter n);
  -- which shutters move depends on the order the switches were flipped.
  local function shutters(...)
    local bits = 0
    for _, n in ipairs({ ... }) do bits = bit.bor(bits, bit.lshift(1, n - 1)) end
    return bits
  end
  local ALL = 0x7FF
  local OPEN_FLOOR = 0x281
  -- by position: the switches on as 1+2+3 (0-6), 7 the emergency switch
  local OPENS = { [0] = 0, shutters(1, 7, 10), shutters(2, 8, 9), shutters(3, 7, 10), shutters(4, 8, 9),
    shutters(5, 7, 10), shutters(6, 8, 9, 11), shutters(3, 5, 6, 8, 9, 11) }
  local SHUTS = { [0] = ALL, shutters(6, 8, 9, 11), shutters(5, 7, 10, 11), shutters(4, 8, 9, 11),
    shutters(3, 7, 10, 11), shutters(2, 8, 9, 11), shutters(1, 7, 10), shutters(1, 2, 4, 7, 10) }
  -- the shutters' cells { x, y, shutter }: 1-6 are 2x2, 7-11 a column of two
  local CELLS = {}
  for n, at in ipairs({ { 16, 6 }, { 10, 6 }, { 2, 6 }, { 2, 10 }, { 10, 10 }, { 16, 10 } }) do
    for _, d in ipairs({ { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } }) do CELLS[#CELLS + 1] = { at[1] + d[1], at[2] + d[2], n } end
  end
  for i, at in ipairs({ { 12, 8 }, { 6, 8 }, { 12, 12 }, { 6, 12 }, { 18, 12 } }) do
    for d = 0, 1 do CELLS[#CELLS + 1] = { at[1], at[2] + d, i + 6 } end
  end

  local function drawDoors()
    local Field = require("src.core.game3.field")
    local doors = ctx.var("VAR_UNDERGROUND_DOORS")
    local layout = assert(ctx.game().data.maps[ctx.session().map].midLayout, "UndergroundDrawDoors: no layout")
    for _, cell in ipairs(CELLS) do
      local x, y = cell[1], cell[2]
      if bit.band(doors, shutters(cell[3])) ~= 0 then
        Field.setMetatile(x, y, OPEN_FLOOR, false)
      else -- shut: the layout's own block, collision and all
        local own = layout.cells[y * layout.width + x + 1]
        Field.setMetatile(x, y, own.mid, own.coll ~= 0)
      end
    end
  end
  ctx.special("UndergroundDrawDoors", drawDoors)
  ctx.special("UndergroundSwitchIsOn", function(script)
    setScriptVar(script, "VAR_RESULT",
      bit.band(bit.rshift(ctx.var("VAR_UNDERGROUND_SWITCHES"), scriptVar(script, "VAR_0x8004")), 1))
  end)
  ctx.special("UndergroundFlipSwitch", function(script)
    local which, switches = scriptVar(script, "VAR_0x8004"), ctx.var("VAR_UNDERGROUND_SWITCHES")
    local position
    if which == 3 then
      switches = bit.band(switches, 8) ~= 0 and 0 or 0xF
      position = switches ~= 0 and 7 or 0
    else
      switches = bit.bxor(switches, bit.lshift(1, which))
      position = bit.band(switches, 1) + bit.band(bit.rshift(switches, 1), 1) * 2 + bit.band(bit.rshift(switches, 2), 1) * 3
    end
    local doors = bit.band(bit.bor(ctx.var("VAR_UNDERGROUND_DOORS"), OPENS[position]), bit.bnot(SHUTS[position]))
    ctx.setVar("VAR_UNDERGROUND_SWITCHES", switches)
    ctx.setVar("VAR_UNDERGROUND_DOORS", bit.band(doors, ALL))
    drawDoors()
  end)

  ---------------------------------------------------------------- WHIRLPOOL

  -- fldeff_whirlpool.c: surfing and facing a whirlpool (MB_WHIRLPOOL, Route
  -- 41's), A runs EventScript_Whirlpool; its field effect flashes the Pokemon's
  -- picture and turns the cell into open sea until the map is loaded again.
  -- The party menu's WHIRLPOOL entry is in whirlpool.lua.
  local Field = require("src.core.game3.field")
  local Collision = require("src.core.game3.collision")
  local MB_WHIRLPOOL, CALM_WATER, FLDEFF_USE_WHIRLPOOL = 0x14, 0x12B, 70
  local STEP = { down = { 0, 1 }, up = { 0, -1 }, left = { -1, 0 }, right = { 1, 0 } }
  local function ahead()
    local d = STEP[Player.facing]
    return Player.cellX + d[1], Player.cellY + d[2]
  end

  local interact = Field.interact
  Field.interact = function(game)
    if interact(game) then return true end
    local Space3 = require("src.core.game3.scripting.space")
    if Field.locked or not Player.surfing or Player.moving or (Space3.vm and Space3.vm:isRunning()) then return false end
    if Collision.behavior(ahead()) ~= MB_WHIRLPOOL then return false end
    return Space3.startScript("EventScript_Whirlpool") and true or false
  end

  local doFieldEffect = FieldEffects.doFieldEffect
  FieldEffects.doFieldEffect = function(id)
    if tonumber(id) ~= FLDEFF_USE_WHIRLPOOL then return doFieldEffect(id) end
    local script = assert(Space.vm and Space.vm.ctx, "WHIRLPOOL outside a script")
    local slot = FieldEffects.fieldEffectArgument(0, 0)
    local x, y = ahead()
    local done = false
    script.stateWait = function() return done end
    ShowMon.start(assert(ctx.session().party[slot + 1], "WHIRLPOOL: no Pokemon in that slot"), {}, function()
      require("src.core.game3.audio").playSe(C.songs.SE_M_WHIRLPOOL)
      Field.setMetatile(x, y, CALM_WATER, false)
      done = true
    end)
    return true
  end

  ---------------------------------------------------------------- GetLocationMusic

  -- Mahogany's souvenir shop plays the hideout's theme while Team Rocket is under
  -- it and Cherrygrove's afterwards; the Radio Tower plays it while they hold it.
  local ModAudio = require("src.core.game3.mod_audio")
  local TOWER = { FR_RADIO_TOWER_1F = true, FR_RADIO_TOWER_2F = true, FR_RADIO_TOWER_3F = true,
    FR_RADIO_TOWER_4F = true, FR_RADIO_TOWER_5F = true }
  local mapSong = ModAudio.mapSong
  ModAudio.mapSong = function(mapId)
    if mapId == "FR_MAHOGANY_TOWN_MART" then
      return ctx.flag("FLAG_CLEARED_ROCKET_HIDEOUT") and C.songs.MUS_CHERRYGROVE_CITY or C.songs.MUS_ROCKET_HIDEOUT
    elseif TOWER[mapId] and ctx.flag("FLAG_RADIO_TOWER_TAKEOVER") and not ctx.flag("FLAG_CLEARED_RADIO_TOWER") then
      return C.songs.MUS_ROCKET_HIDEOUT
    end
    return mapSong(mapId)
  end
end
