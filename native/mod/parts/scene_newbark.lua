-- New Bark Town at the start of the Johto campaign: Elm's lab, the starter,
-- Gold's first battle, the errand and Silver.
--   exports.startElmsLab()   the scenario start `elmslab`: the state the Theft's own
--                            script leaves (pokeTBD/data/maps/TheftShip_Cabin/scripts.inc)
return function(mod, ctx)
  local Map = require("src.core.game3.map")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local out = ctx.exports

  local LAB = "FR_NEW_BARK_TOWN_ELMS_LAB"

  -- The Send-off start, Oak beaten at the harbour (VermilionCity_EventScript_ProfOak:
  -- the party healed, his trainer flag), then TheftShip_Cabin_EventScript_Theft from
  -- `special TheftTakeEverything` to its warp.
  local function afterTheTheft()
    out.scenario("sendoff")
    for _, mon in ipairs(ctx.session().party) do mon.hp, mon.status = mon.maxHp, nil end -- special HealPlayerParty
    Flags.setTrainerDefeated(Space.store, ctx.C.trainers.TRAINER_PKMN_PROF_PROF_OAK, true) -- VAR_STARTER_MON is 0 in a start
    out.theftTake()
    ctx.setFlag("FLAG_HIDE_THEFT_SHIP_ROCKETS", true)
    ctx.setFlag("FLAG_HIDE_VERMILION_CITY_PROF_OAK", true)
  end

  -- `elmslab`: on a NEW game that is on the field. The lab's own script (scene 0) then plays.
  function out.startElmsLab()
    afterTheTheft()
    ctx.state().scenario = "elmslab"
    Map.load(nil, ctx.game(), LAB, { x = 6, y = 4, facing = "up" })
  end

  -- `elmslab` advanced to the end of Elm's errand, for the scenes that follow it:
  -- what the lab's scripts (the starter, Elm's gifts, Gold) and Mr. Pokemon's
  -- (Route30_MrPokemonsHouse_EventScript_Errand) leave, standing in front of him.
  -- starter: 0 CYNDAQUIL, 1 TOTODILE, 2 CHIKORITA (VAR_JOHTO_STARTER).
  local STARTERS = { [0] = "CYNDAQUIL", [1] = "TOTODILE", [2] = "CHIKORITA" }
  function out.startAfterErrand(starter)
    local C = ctx.C
    local mine, golds, silvers = STARTERS[starter], STARTERS[(starter + 1) % 3], STARTERS[(starter + 2) % 3]
    afterTheTheft()
    require("src.core.game3.heal_locations").applyToSession(ctx.session(), C.heal_locations.HEAL_LOCATION_NEW_BARK_TOWN)
    ctx.setVar("VAR_JOHTO_STARTER", starter)
    ctx.setFlag("FLAG_SYS_POKEMON_GET", true)
    assert(require("src.core.game3.party").giveMon(ctx.session(), C.species["SPECIES_" .. mine], 5))
    local Bag = require("src.core.game3.bag")
    Bag.add(ctx.session().bag, C.items.ITEM_POKE_BALL, 5)
    Bag.add(ctx.session().bag, C.items.ITEM_POTION, 1)
    for _, name in ipairs({ mine, golds, silvers }) do ctx.setFlag("FLAG_HIDE_ELMS_LAB_" .. name .. "_BALL", true) end
    ctx.setFlag("FLAG_HIDE_GOLD_AT_HOME", true)
    Flags.setTrainerDefeated(Space.store, C.trainers["TRAINER_GOLD_ELMS_LAB_" .. golds], true)
    ctx.setFlag("FLAG_GOT_MYSTERY_EGG", true)
    ctx.setFlag("FLAG_HIDE_NEW_BARK_TOWN_SILVER", true)
    ctx.setFlag("FLAG_HIDE_ELMS_LAB_OFFICER", false)
    ctx.setVar("VAR_MAP_SCENE_CHERRYGROVE_CITY", 1)
    ctx.setVar("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB", 4)
    ctx.state().scenario = "elmslab"
    Map.load(nil, ctx.game(), "FR_ROUTE_30_MR_POKEMONS_HOUSE", { x = 4, y = 5, facing = "up" })
  end

  ---------------------------------------------------------------- white-out to the lab

  -- heal_location.c, SetWhiteoutRespawnWarpAndHealerNpc: the lab's respawn tile is
  -- (6, 4), in front of Elm. The importer gives every respawn map but FireRed's
  -- special ones a Pokemon Center's tile (7, 4).
  local HealLocations = require("src.core.game3.heal_locations")
  local applyToSession = HealLocations.applyToSession
  HealLocations.applyToSession = function(session, id)
    local ok = applyToSession(session, id)
    if ok and session.healMap == LAB then session.healX, session.healY = 6, 4 end
    return ok
  end

  -- field_screen_effect.c, Task_RushInjuredPokemonToCenter: when the last heal
  -- location is New Bark Town the text is gText_PlayerScurriedToElmsLab and the
  -- script that follows is EventScript_AfterWhiteOutElmHeal (Elm heals the party).
  local Rush = require("src.ui.game3.whiteout_rush")
  local RomText = require("src.core.game3.rom_text")
  local Font = require("src.ui.game3.frlg_font")
  local toElm = false
  local start = Rush.start
  Rush.start = function(game, session, opts)
    start(game, session, opts)
    toElm = session.healMap == LAB
    if toElm then
      local st = Rush._state
      -- strings.c, gText_PlayerScurriedToElmsLab (a C string: the import has the scripts' texts
      -- and FireRed's named ones). The ending is FireRed's own, from the text it replaces.
      local name = session.name or ""
      local ending = RomText.plain("gText_PlayerScurriedBackHome", { playerName = name }):match("harm(.*)$") or ""
      st.text = name .. " scurried back to PROF. ELM's\nLAB, protecting the exhausted and\nfainted POKéMON from further harm" .. ending
      st.total = Font.countChars(st.text)
    end
  end
  local startScript = Space.startScript
  Space.startScript = function(key, ...)
    if key == "EventScript_AfterWhiteOutHeal" and toElm then
      toElm = false
      key = "EventScript_AfterWhiteOutElmHeal" -- a global script the hack added: the import names those
    end
    return startScript(key, ...)
  end
end
