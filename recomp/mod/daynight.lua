-- Day and night (issue #56): one clock drives the light outdoors and which
-- Pokemon live in the grass. FireRed has no clock; Crystal and HeartGold do.
--   Encounters follow Crystal's three times of day (MORN from 4, DAY from 10,
--   NITE from 18), as its tables are written (pokecrystal/constants/misc_constants.asm).
--   The light changes gradually instead of in three steps, and has HeartGold's
--   orange evening, which Crystal lacks: the native engine draws in full colour,
--   so a tint needs no palette tricks.
-- The clock is the computer's. A test (or a debug key later) can set the hour.

local DayNight = {}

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

DayNight.override = nil -- an hour (0 to 24, fractions allowed) set by a test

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

-- `tables`: map id -> { morn = table, day = table, nite = table } (johto_maps.lua).
function DayNight.install(mod, tables, currentMap)
  local FieldView = require("src.core.game3.field_view")
  local Encounters = require("src.core.game3.encounters")

  -- The light: drawn over the finished picture of the world and its people,
  -- before text boxes and menus, which stay white.
  local draw = FieldView.draw
  FieldView.draw = function(game, w, h, opts)
    draw(game, w, h, opts)
    if opts and opts.prepareOnly then return end
    local def = game and game.data and game.data.maps[currentMap()]
    if not (def and OUTDOORS[def.mapType]) then return end
    local r, g, b = DayNight.light()
    if r == 1 and g == 1 and b == 1 then return end
    love.graphics.push("all")
    love.graphics.setBlendMode("multiply", "premultiplied")
    love.graphics.setColor(r, g, b, 1)
    love.graphics.rectangle("fill", -4096, -4096, 8192, 8192)
    love.graphics.pop()
  end

  -- The grass: the table for the time of day, swapped in when the time changes.
  local applied
  mod.hooks:wrap("input.step", function(next, game, dt)
    local period = DayNight.period()
    if period ~= applied then
      applied = period
      Encounters.ensureLoaded()
      for mapId, byPeriod in pairs(tables) do Encounters._tables[mapId] = { land = byPeriod[period] } end
    end
    return next(game, dt)
  end)
end

return DayNight
