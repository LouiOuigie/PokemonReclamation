-- Day and night on Route 29 (issue #56): the same walk into the grass at noon and at
-- night. The light and the wild Pokemon follow one clock, which the driver sets.
-- Run: recomp/run.sh daynight
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "daynight")
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local Battle = require("src.core.game3.battle")
  local State = require("src.core.game3.battle.state")
  local Encounters = require("src.core.game3.encounters")
  local DayNight = L.tbd().DayNight

  local function slots()
    local seen, list = {}, {}
    for _, slot in ipairs(Encounters.tableFor("FR_ROUTE29").land.slots) do
      if not seen[slot.species] then seen[slot.species] = true; list[#list + 1] = slot.species end
    end
    table.sort(list)
    return table.concat(list, " "), seen
  end

  -- Walk up and down in the tall grass south of the route's east end until something appears.
  local function meet(limit)
    for _ = 1, limit do
      for _, direction in ipairs({ "left", "right" }) do
        game.input.state[direction] = true
        for _ = 1, 40 do
          L.wait(1)
          if Battle.isActive() then break end
        end
        game.input.state[direction] = false
        if Battle.isActive() then
          L.toCommand()
          return State.displayName(Battle.getState().enemy)
        end
      end
    end
  end
  local function flee()
    L.tap("down"); L.wait(6); L.tap("right"); L.wait(6); L.tap("a") -- RUN
    L.through(function() return not Battle.isActive() end, "a", 2000, true)
    L.through(function() return true end)
  end

  -- The longest run of tall grass (metatile 0x00D) in the east half of the route.
  local record = L.tbd().Johto.maps.FR_ROUTE29
  local grass = { length = 0 }
  for y = 0, record.height - 1 do
    local run = 0
    for x = 30, record.width - 1 do
      local isGrass = record.blocks[y * record.width + x + 1] % 1024 == 0x00D
      run = isGrass and run + 1 or 0
      if run > grass.length then grass = { length = run, x = x - run + 1, y = y } end
    end
  end
  L.note(("tall grass: %d tiles from %d,%d"):format(grass.length, grass.x, grass.y))

  for _, case in ipairs({
    { hour = 12, period = "day", want = "SENTRET", never = "HOOTHOOT" },
    { hour = 22, period = "nite", want = "HOOTHOOT", never = "SENTRET" },
  }) do
    DayNight.override = case.hour
    pcall(Map.load, nil, game, "FR_ROUTE29", { x = grass.x + 1, y = grass.y, facing = "down" })
    L.wait(90)
    L.check(L.session().map == "FR_ROUTE29", ("%d:00 on Route 29 at %d,%d"):format(case.hour, Player.cellX, Player.cellY))
    L.check(DayNight.period() == case.period, "the time of day is " .. case.period)
    local names, has = slots()
    L.check(has[case.want] and not has[case.never], ("the grass at %d:00 holds: %s"):format(case.hour, names))
    L.shot(("%02d-route29.png"):format(case.hour))
    local met, found = {}, false
    for _ = 1, 12 do
      local name = meet(30)
      if not name then break end
      met[#met + 1] = name
      if name == case.want then
        found = true
        L.shot(("%02d-wild-%s.png"):format(case.hour, name:lower()))
      end
      L.check(name ~= case.never, ("%d:00: met %s"):format(case.hour, name))
      flee()
      if found then break end
    end
    L.check(found, ("met a %s at %d:00 (met: %s)"):format(case.want, case.hour, table.concat(met, ", ")))
  end
  DayNight.override = 18.5
  pcall(Map.load, nil, game, "FR_NEW_BARK_TOWN", { x = 10, y = 9, facing = "down" })
  L.wait(90)
  L.shot("18-new-bark-evening.png")
  L.finish()
end
