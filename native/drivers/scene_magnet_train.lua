-- scene: magnet-train (the Magnet Train between Goldenrod and Saffron, both ways)
-- Starts: scenario magnettrain (outside Goldenrod's station); walks in by the station's door.
-- Covers: before the train runs (the officer's refusal, VAR_RECLAMATION_SCENE turned back for
-- it); NO; YES; the boarding walk; the ride (the hack's cutscene, C: entering, keeping pace,
-- leaving, the fade, its jingle); the other station at 11,6, the walk off, the arrival words,
-- the officer back in the gate; the same back; out through the station's doors into each city.
-- There is no PASS in the hack (the officer lets the player board once the train runs).
-- Does not cover: hearing the jingle and the door chime; the GBA's frame-exact timing.
-- Run: tools/native.py run scene_magnet_train    pictures: tools/native.py sheet .tbd/native/scene_magnet_train
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_magnet_train")
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Audio = require("src.core.game3.audio")
  local Choice = require("src.ui.game3.choice")
  if not L.startScenario("magnettrain") then return L.finish() end
  local ctx = L.tbd().ctx
  local Ride = L.tbd().MagnetTrain
  local shots = 0
  local function shot(name) shots = shots + 1; L.shot(("%02d-%s.png"):format(shots, name)) end
  local function at(map, x, y) return L.session().map == map and (not x or (Player.cellX == x and Player.cellY == y)) end
  local function spot(id) local eo = Objects.find(id) return eo and ("%d,%d %s"):format(eo.cellX, eo.cellY, tostring(eo.facing)) or "nobody" end
  local function done() return L.through(function() return not L.busy() end, "a") end
  local OFFICER = 1
  local function ask(key, tag)
    L.goTo(9, 10)
    L.face("up")
    L.lines()
    L.tap("a")
    L.untilText("Will you ride?", "a", 900)
    for _ = 1, 200 do if Choice.isOpen() then break end L.wait(1) end
    L.wait(10)
    shot(tag .. "-question")
    L.tap(key)
  end
  -- From YES to the arrival: pictures of the walk and the ride.
  local function ride(tag, to, song)
    L.untilText("Right this way", "a", 600)
    shot(tag .. "-right-this-way")
    L.through(function() return Ride.active end, "a", 1500, true)
    L.check(Ride.active, tag .. ": the ride starts")
    L.check(Ride.eastbound == (tag == "east"), tag .. ": the train runs " .. tag)
    local current = Audio.currentSong()
    L.check(tonumber(type(current) == "table" and current.id or current) == ctx.C.songs.MUS_MAGNET_TRAIN, tag .. ": MUS_MAGNET_TRAIN plays")
    for _, frame in ipairs({ 40, 100, 220, 320, 345, 385 }) do
      for _ = 1, 900 do if not Ride.active or Ride.timer >= frame then break end L.wait(1) end
      shot(("%s-ride-%03d"):format(tag, frame))
    end
    local longest = 0
    for _ = 1, 900 do if not Ride.active then break end longest = Ride.timer L.wait(1) end
    L.check(not Ride.active and longest >= 370, tag .. ": the ride ends after " .. longest .. " frames")
    for _ = 1, 600 do if at(to) then break end L.wait(1) end
    L.check(at(to), tag .. ": arrived in " .. to .. " (" .. L.where() .. ")")
    L.wait(12)
    shot(tag .. "-arriving")
    L.untilText("We have arrived", "a", 1500)
    shot(tag .. "-arrived")
    L.check(at(to, 9, 10) and Player.facing == "up" and spot(OFFICER) == "9,9 down",
      ("%s: the player walked off through the gate and the officer is back in it (%s %s; officer %s)"):format(tag, L.where(),
        tostring(Player.facing), spot(OFFICER)))
    done()
    L.saidInOrder(L.lines(), { "We have arrived in " .. song, "We hope to see you again!" }, tag .. ": the arrival words")
    L.check(ctx.var("VAR_MAGNET_TRAIN_ARRIVAL") == 0, tag .. ": VAR_MAGNET_TRAIN_ARRIVAL is 0 again")
    shot(tag .. "-after")
  end
  local function enter(city, door, station)
    L.repel()
    L.goTo(door[1], door[2] + 1)
    L.step("up")
    L.settle(600)
    L.check(at(station), "into the station by its door from " .. city .. ": " .. L.where())
    shot("station-" .. station:sub(4, 12):lower())
    L.wait(180)
    shot("station-later-" .. station:sub(4, 12):lower())
  end
  local function leave(city)
    L.goTo(8, 16)
    L.step("down")
    L.step("down") -- on the door mat: an arrow warp
    L.settle(600)
    L.check(at(city), "out of the station into " .. city .. ": " .. L.where())
    shot("out-" .. city:sub(4):lower())
  end

  local GOLDENROD, SAFFRON = "FR_GOLDENROD_CITY_MAGNET_TRAIN_STATION", "FR_SAFFRON_CITY_MAGNET_TRAIN_STATION"
  enter("FR_GOLDENROD_CITY", { 11, 15 }, GOLDENROD)
  L.check(spot(OFFICER) == "9,9 down", "the officer stands in the fence's gate: " .. spot(OFFICER))
  -- before the train runs
  ctx.setVar("VAR_RECLAMATION_SCENE", 5)
  L.goTo(9, 10)
  L.face("up")
  L.lines()
  L.tap("a")
  L.untilText("not in service", "a", 600)
  shot("not-running")
  done()
  L.saidInOrder(L.lines(), { "I'm sorry. The MAGNET TRAIN is not in service at the moment." }, "before it runs")
  ctx.setVar("VAR_RECLAMATION_SCENE", 7)
  ask("b", "no")
  L.untilText("see you again", "a", 600)
  shot("come-again")
  done()
  L.saidInOrder(L.lines(), { "Welcome to the MAGNET TRAIN!", "The next train goes to SAFFRON CITY, in KANTO. Will you ride?",
    "We hope to see you again!" }, "Goldenrod's words, NO")
  L.check(at(GOLDENROD, 9, 10), "nothing moved")
  ask("a", "east")
  ride("east", SAFFRON, "SAFFRON CITY.")
  leave("FR_SAFFRON_CITY")
  enter("FR_SAFFRON_CITY", { 18, 14 }, SAFFRON)
  ask("a", "west")
  ride("west", GOLDENROD, "GOLDENROD CITY.")
  leave("FR_GOLDENROD_CITY")
  L.finish()
end
