-- Day and night (issue #56): one clock drives the light outdoors and which
-- Pokemon live in the grass. FireRed has no clock; Crystal and HeartGold do.
--   Encounters follow Crystal's three times of day (MORN from 4, DAY from 10,
--   NITE from 18). The tables come from native/gen_encounters.py: the ROM
--   hack's own slots, levels and rates, with Crystal's species for the time.
--   The light changes gradually instead of in three steps and has HeartGold's
--   orange evening: the native engine draws in full colour, so a tint needs no
--   palette tricks. Text boxes, menus and the map-name frame stay as FireRed's.
-- The clock is the computer's. A test sets `override` to an hour.
return function(mod, ctx)
  local FieldView = require("src.core.game3.field_view")
  local Encounters = require("src.core.game3.encounters")
  local Catalog = require("src.import.gba.map_catalog")
  local BattleBg = require("src.core.game3.battle.bg")
  local Battle = require("src.core.game3.battle")
  local byMap = require("mods.pokemontbd.data.encounters")

  local DayNight = {
    override = nil,      -- an hour (0 to 24, fractions allowed) set by a test
    battleLight = true,  -- the same light on the battle background (the one switch for it)
  }

  -- hour -> the colour everything outdoors is multiplied by. Between two rows
  -- the colour is blended.
  local LIGHT = {
    { 0.0, 0.42, 0.48, 0.82 },  -- night
    { 4.0, 0.42, 0.48, 0.82 },
    { 6.0, 0.95, 0.80, 0.78 },  -- dawn
    { 9.0, 1.00, 1.00, 1.00 },  -- day
    { 17.0, 1.00, 1.00, 1.00 },
    { 18.5, 1.00, 0.74, 0.58 }, -- evening
    { 20.0, 0.42, 0.48, 0.82 }, -- night
    { 24.0, 0.42, 0.48, 0.82 },
  }
  -- FireRed's map types that are under the sky: town, city, route, sea route.
  local OUTDOORS = { [1] = true, [2] = true, [3] = true, [6] = true }

  function DayNight.hour()
    if DayNight.override then return DayNight.override end
    local now = os.date("*t")
    return now.hour + now.min / 60
  end

  function DayNight.period(hour)
    hour = hour or DayNight.hour()
    if hour >= 18 or hour < 4 then return "nite" end
    if hour < 10 then return "morn" end
    return "day"
  end

  function DayNight.light(hour)
    hour = (hour or DayNight.hour()) % 24
    for i = 1, #LIGHT - 1 do
      local a, b = LIGHT[i], LIGHT[i + 1]
      if hour >= a[1] and hour <= b[1] then
        local t = (hour - a[1]) / (b[1] - a[1])
        return a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t, a[4] + (b[4] - a[4]) * t
      end
    end
    return 1, 1, 1
  end

  local function outdoors()
    local game = ctx.game()
    local def = game and game.session and game.data and game.data.maps[game.session.map]
    return def ~= nil and OUTDOORS[def.mapType] == true
  end
  DayNight.outdoors = outdoors

  local function shade(r, g, b)
    love.graphics.push("all")
    love.graphics.setShader()
    love.graphics.setBlendMode("multiply", "premultiplied")
    love.graphics.setColor(r, g, b, 1)
    love.graphics.rectangle("fill", -4096, -4096, 8192, 8192)
    love.graphics.pop()
  end

  -- The light: drawn over the finished picture of the world and its people,
  -- before text boxes and menus, which stay white.
  local draw = FieldView.draw
  FieldView.draw = function(game, w, h, opts)
    draw(game, w, h, opts)
    if opts and opts.prepareOnly then return end
    if not outdoors() then return end
    local r, g, b = DayNight.light()
    if r == 1 and g == 1 and b == 1 then return end
    shade(r, g, b)
  end

  -- The same light on the battle's background (not on the Pokemon, the health
  -- boxes or the text), for a battle that began outdoors.
  local drawBg = BattleBg.draw
  BattleBg.draw = function(...)
    local drawn = drawBg(...)
    if drawn and DayNight.battleLight and Battle.isActive() and outdoors() then
      local r, g, b = DayNight.light()
      if not (r == 1 and g == 1 and b == 1) then shade(r, g, b) end
    end
    return drawn
  end

  -- The grass, the caves and the fishing spots: the table for the time of day,
  -- put in place when the time changes (and again when the engine reloads its tables).
  local function slots(rows)
    local out = {}
    for i, row in ipairs(rows) do out[i] = { species = ctx.species(row[1]), minLevel = row[2], maxLevel = row[3] } end
    return out
  end
  local appliedPeriod, appliedTables
  function DayNight.apply()
    local period = DayNight.period()
    Encounters.ensureLoaded()
    if period == appliedPeriod and appliedTables == Encounters._tables then return end
    appliedPeriod, appliedTables = period, Encounters._tables
    for name, terrains in pairs(byMap) do
      -- The engine files one map's table under several names: change every one of them.
      local home = assert(Encounters._tables[Catalog.pretToEngine(name)], "no wild table for " .. name)
      for _, entry in pairs(Encounters._tables) do
        if entry.mapGroup == home.mapGroup and entry.mapNum == home.mapNum then
          for terrain, periods in pairs(terrains) do
            entry[terrain] = { rate = periods[period].rate, slots = slots(periods[period].slots) }
          end
        end
      end
    end
  end
  ctx.onFrame(DayNight.apply)

  mod.exports.DayNight = DayNight
end
