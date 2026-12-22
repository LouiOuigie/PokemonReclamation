-- Team Rocket's arc in Johto: what the Lake of Rage, the Mahogany hideout, the
-- Radio Tower takeover, Goldenrod's Underground and the Whirl Islands need from
-- the ROM hack's C.
--   field_specials.c   MakeScriptedWildMonShiny (the RED GYARADOS)
--   field_effect.c     NpcFlyAway (Lance leaves the Lake; also Pallet Town's)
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
