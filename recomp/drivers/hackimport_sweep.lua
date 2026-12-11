-- Spike: every map that only the ROM hack has, loaded once from the imported hack ROM.
-- Reports maps that fail to load and what the script engine skipped on the way.
-- Run: recomp/hackimport.sh hackimport_sweep
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "hackimport_sweep")
  local U = require("tests.drivers.util")
  local Map = require("src.core.game3.map")
  local MapCatalog = require("src.import.gba.map_catalog")
  local Audio = require("src.core.game3.audio")

  for _ = 1, 900 do if game.phase == "boot" and game.boot then break end U.wait(1) end
  game:_handleBootAction({ action = "new_game", name = "LOUIE", gender = 0 })
  for _ = 1, 4000 do if game.phase == "field" then break end U.wait(1) end
  L.wait(60)
  L.through(function() return true end, "a", 600)

  local vanilla = {}
  for _, group in pairs(require("src.import.gba.map_groups_firered").groups) do
    for _, name in ipairs(group.maps) do vanilla[name] = true end
  end
  local groups = require("src.import.gba.tbd_symbols").groups()
  local loaded, failed, stuck, songs, moved = 0, {}, {}, {}, {}
  for gi = 0, #groups.group_order - 1 do
    for _, name in ipairs(groups.groups[gi].maps) do
      if not vanilla[name] then
        local id = MapCatalog.pretToEngine(name)
        local def = game.data.maps[id]
        local x, y = math.floor((def.width or 10) / 2), math.floor((def.height or 10) / 2)
        local ok, err = pcall(Map.load, nil, game, id, { x = x, y = y, facing = "down" })
        if ok then err = nil end
        local fine = ok and game.session.map == id
        local arrived = fine
        if ok then
          local okRun, errRun = pcall(function()
            L.wait(30)
            for f = 1, 400 do -- a map script may talk or walk: press A until it is over
              if not L.busy() then break end
              if f % 12 == 0 then L.tap("a") else L.wait(1) end
              if f == 400 then stuck[#stuck + 1] = id end
            end
          end)
          if not okRun then fine, err = false, errRun end
        end
        if fine and arrived then
          if game.session.map ~= id then moved[#moved + 1] = id .. " -> " .. tostring(game.session.map) end
          loaded = loaded + 1
          local now = Audio.currentSong()
          songs[tostring(now and now.id)] = true
        else
          if type(err) == "table" then -- an engine error object: show what it carries
            local parts = {}
            for k, v in pairs(err) do parts[#parts + 1] = tostring(k) .. "=" .. tostring(v):sub(1, 300) end
            err = table.concat(parts, "; ")
          end
          failed[#failed + 1] = id .. ": " .. tostring(err or ("ended on " .. tostring(game.session.map)))
        end
      end
    end
  end
  local songList = {}
  for id in pairs(songs) do songList[#songList + 1] = id end
  table.sort(songList, function(a, b) return (tonumber(a) or 0) < (tonumber(b) or 0) end)
  L.note("songs heard on the way: " .. table.concat(songList, " "))
  if #moved > 0 then L.note("the middle tile sent the player on (a warp or a script): " .. table.concat(moved, ", ")) end
  for _, line in ipairs(failed) do L.note("failed: " .. line) end
  if #stuck > 0 then L.note("a script still ran after 400 frames on: " .. table.concat(stuck, " ")) end
  L.check(#failed == 0, ("%d hack-only maps loaded, %d failed"):format(loaded, #failed))
  L.finish()
end
