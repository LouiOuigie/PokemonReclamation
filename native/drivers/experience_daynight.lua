-- Day and night on the imported game (issue #56): the light at noon, in the evening and at
-- night on three Johto maps (a town, a town by the sea, a route), a lit room that stays lit,
-- and the same patch of grass on two routes at noon and at night. The driver sets the clock.
-- Run: tools/native.py run experience_daynight      then LOOK: tools/native.py sheet .tbd/native/experience_daynight
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/native/drivers/lib.lua")(game, "experience_daynight")
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local Battle = require("src.core.game3.battle")
  local State = require("src.core.game3.battle.state")
  local Encounters = require("src.core.game3.encounters")
  local Party = require("src.core.game3.party")
  local Collision = require("src.core.game3.collision")
  local tbd = L.tbd()
  local DayNight, ctx = tbd.DayNight, tbd.ctx
  L.check(DayNight ~= nil, "the day and night part is loaded")

  -- Screenshots are numbered in the order taken, as `tools/native.py sheet` wants them.
  local taken = 0
  local function shot(name)
    taken = taken + 1
    L.shot(("%02d-%s.png"):format(taken, name))
  end

  local sess = L.session()
  sess.party = {}
  L.check(Party.giveMon(sess, ctx.species("TYPHLOSION"), 40), "a party to meet wild Pokemon with")

  local function go(map, x, y, hour)
    DayNight.override = hour
    pcall(Map.load, nil, game, map, { x = x, y = y, facing = "down" })
    L.wait(90)
    return L.check(L.session().map == map, ("%s at %s:00 (%d,%d)"):format(map, tostring(hour), Player.cellX, Player.cellY))
  end

  ---------------------------------------------------------------- the light
  L.check(DayNight.period(3.9) == "nite" and DayNight.period(4) == "morn" and DayNight.period(10) == "day"
    and DayNight.period(17.9) == "day" and DayNight.period(18) == "nite", "Crystal's time bands: MORN from 4, DAY from 10, NITE from 18")
  local places = {
    { "FR_NEW_BARK_TOWN", 10, 9, "newbark" },
    { "FR_CHERRYGROVE_CITY", 30, 12, "cherrygrove" }, -- the town by the sea
    { "FR_ROUTE_32", 12, 40, "route32" },             -- the route with the pier
    { "FR_VIOLET_CITY", 20, 30, "violet" },
  }
  for _, place in ipairs(places) do
    for _, time in ipairs({ { 12, "1day" }, { 18.5, "2evening" }, { 22, "3night" }, { 6, "4dawn" } }) do
      if go(place[1], place[2], place[3], time[1]) then
        shot(("light-%s-%s"):format(place[4], time[2]))
      end
    end
  end
  -- Indoors nothing changes: the lab at night.
  if go("FR_NEW_BARK_TOWN_ELMS_LAB", 6, 11, 22) then
    L.check(not DayNight.outdoors(), "a room is not under the sky")
    shot("light-lab-3night")
  end

  ---------------------------------------------------------------- the grass
  local function names(map, terrain)
    local seen, list = {}, {}
    for _, slot in ipairs(Encounters.tableFor(map)[terrain].slots) do
      local name = ctx.C.speciesName and ctx.C.speciesName[slot.species] or nil
      if not name then
        for key, value in pairs(ctx.C.species) do
          if value == slot.species and key ~= "SPECIES_EGG" then name = key:gsub("^SPECIES_", "") break end
        end
      end
      if not seen[name] then seen[name] = true; list[#list + 1] = name end
    end
    table.sort(list)
    return table.concat(list, " "), seen
  end

  -- The longest run of tall grass one can walk along, on the loaded map.
  local function grassRun(def)
    local best = { length = 0 }
    for y = 0, def.height - 1 do
      local run = 0
      for x = 0, def.width - 1 do
        local ok = Encounters.terrainAt(x, y) == "land" and not (Collision.isSolid and Collision.isSolid(x, y))
        run = ok and run + 1 or 0
        if run > best.length then best = { length = run, x = x - run + 1, y = y } end
      end
    end
    return best
  end

  local function meet(limit)
    for _ = 1, limit do
      for _, direction in ipairs({ "right", "left" }) do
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

  -- For each route: species only out by day and species only out at night there
  -- (native/gen_encounters.py prints the lists).
  local function set(words)
    local out = {}
    for word in words:gmatch("%S+") do out[word] = true end
    return out
  end
  for _, route in ipairs({
    { map = "FR_ROUTE_29", tag = "route29", day = "HOPPIP PIDGEY SENTRET", nite = "HOOTHOOT" },
    { map = "FR_ROUTE_31", tag = "route31", day = "CATERPIE HOPPIP PIDGEY WEEDLE", nite = "GASTLY HOOTHOOT POLIWAG SPINARAK ZUBAT" },
  }) do
    local grass
    for _, case in ipairs({ { 12, "day", route.day, route.nite }, { 22, "nite", route.nite, route.day } }) do
      local hour, period, want, never = case[1], case[2], set(case[3]), set(case[4])
      go(route.map, grass and grass.x or 1, grass and grass.y or 1, hour)
      if not grass then
        grass = grassRun(game.data.maps[route.map])
        L.note(("%s: tall grass, %d tiles from %d,%d"):format(route.map, grass.length, grass.x, grass.y))
        go(route.map, grass.x, grass.y, hour)
      end
      L.check(DayNight.period() == period, "the time of day is " .. period)
      local list, has = names(route.map, "land")
      local right = true
      for name in pairs(want) do right = right and has[name] end
      for name in pairs(never) do right = right and not has[name] end
      L.check(right, ("%s at %d:00 holds: %s"):format(route.map, hour, list))
      shot(("grass-%s-%s"):format(route.tag, period))
      local met, found = {}, false
      for _ = 1, 14 do
        local name = meet(30)
        if not name then break end
        met[#met + 1] = name
        L.check(not never[name], ("%d:00 on %s: met %s"):format(hour, route.map, name))
        if want[name] then
          found = true
          shot(("wild-%s-%s-%s"):format(route.tag, period, name:lower()))
          if period == "nite" and route.tag == "route29" then
            -- The same night battle with FireRed's own daytime background, for comparing.
            DayNight.battleLight = false
            L.wait(20)
            shot("wild-route29-nite-firered-light")
            DayNight.battleLight = true
          end
        end
        flee()
        if found then break end
      end
      L.check(found, ("met a Pokemon of the %s at %d:00 on %s (met: %s)"):format(period == "day" and "day" or "night",
        hour, route.map, table.concat(met, ", ")))
    end
  end

  ---------------------------------------------------------------- fishing and surfing tables
  DayNight.override = 12; DayNight.apply()
  local day = names("FR_OLIVINE_CITY", "fishing")
  DayNight.override = 22; DayNight.apply()
  local nite = names("FR_OLIVINE_CITY", "fishing")
  L.check(day:find("CORSOLA") and not day:find("STARYU") and nite:find("STARYU") and not nite:find("CORSOLA"),
    ("Olivine's fishing: by day %s; at night %s"):format(day, nite))
  local kanto = names("FR_ROUTE1", "land")
  L.check(not kanto:find("HOOTHOOT"), "Kanto's Route 1 keeps FireRed's table at night: " .. kanto)
  DayNight.override = nil
  L.finish()
end
