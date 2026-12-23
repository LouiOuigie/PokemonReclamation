-- HM09 WHIRLPOOL in the party menu (game/src/party_menu.c CursorCB_FieldMove and
-- fldeff_whirlpool.c SetUpFieldMove_Whirlpool). The A press on a whirlpool, the
-- badge rule and the field effect are parts/scene_rocket.lua's.
return function(mod, ctx)
  local MB_WHIRLPOOL = 0x14
  local STEP = { down = { 0, 1 }, up = { 0, -1 }, left = { -1, 0 }, right = { 1, 0 } }
  -- The other field moves a party menu lists, for the ROM hack's row order
  -- (the moves' own order in the Pokemon's move list).
  local OTHERS = { "FLASH", "CUT", "FLY", "STRENGTH", "SURF", "ROCK_SMASH", "WATERFALL",
    "TELEPORT", "DIG", "MILK_DRINK", "SOFTBOILED", "SWEET_SCENT" }

  local function moveId(m) return tonumber(type(m) == "table" and m.id or m) end

  local function choose(mon)
    local PartyMenu = require("src.ui.game3.party_menu")
    local RomText = require("src.core.game3.rom_text")
    local Audio = require("src.core.game3.audio")
    local function refuse(key)
      PartyMenu.showStdMessage(RomText.plain(key), function() PartyMenu.mode = "list" end)
    end
    if not ctx.flag("FLAG_JOHTO_BADGE07_GET") then
      -- the two-page box, as the ROM's DisplayPartyMenuMessage
      return PartyMenu.showMessage(RomText.plain("gText_CantUseUntilNewBadge"), function() PartyMenu.mode = "list" end)
    end
    local Player = require("src.core.game3.player")
    local Collision = require("src.core.game3.collision")
    local d = STEP[Player.facing] or STEP.down
    if not (Player.surfing and Collision.behavior(Player.cellX + d[1], Player.cellY + d[2]) == MB_WHIRLPOOL) then
      return refuse("gText_CantUseHere")
    end
    local slot
    for i, other in ipairs(PartyMenu._party or {}) do if other == mon then slot = i - 1 end end
    assert(slot, "WHIRLPOOL: the chosen Pokemon is not in the party")
    PartyMenu.close()
    local StartMenu = package.loaded["src.ui.game3.start_menu"]
    if StartMenu and StartMenu.isOpen() then StartMenu.close(true) end
    require("src.core.game3.field_effects").setFieldEffectArgument(0, slot)
    assert(require("src.core.game3.scripting.space").startScript("EventScript_FldEffWhirlpool"),
      "no EventScript_FldEffWhirlpool")
    Audio.playSe(ctx.C.songs.SE_SELECT)
  end

  mod.hooks:wrap("ui.party.submenu", function(next, game, items, mon, context)
    items = next(game, items, mon, context)
    if (context and context.battle) or not mon or mon.isEgg or mon.egg then return items end
    local whirlpool = ctx.move("WHIRLPOOL")
    local field = {}
    for _, name in ipairs(OTHERS) do field[ctx.C.moves["MOVE_" .. (name == "SOFTBOILED" and "SOFT_BOILED" or name)]] = true end
    local before = 0
    for _, m in ipairs(mon.moves or {}) do
      local id = moveId(m)
      if id == whirlpool then
        -- after SUMMARY and the field moves that come before it in the move list
        local at = math.min(2 + before, #items + 1)
        table.insert(items, at, { label = require("src.core.game3.pokemon").moveName(whirlpool), onSelect = choose, fieldMove = true })
        break
      end
      if id and field[id] then before = before + 1 end
    end
    return items
  end)
end
