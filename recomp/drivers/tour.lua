-- The round trip, played once for the camera: New Bark Town -> Route 29 -> New Bark Town, with
-- the day and night walks, the pulled-back camera, the two music arrangements and the
-- portraits. Each part is a clip with the sound the engine played (rec.lua).
-- Run: recomp/tour.sh   (this driver, then the soundtrack and the joined video)
local record = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/rec.lua")
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "tour")
  record(game, L)
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local Battle = require("src.core.game3.battle")
  local State = require("src.core.game3.battle.state")
  local Anim = require("src.core.game3.battle.anim")
  local Message = require("src.ui.game3.message")
  local ModAudio = require("src.core.game3.mod_audio")
  local StartMenu = require("src.ui.game3.start_menu")
  local Zoom = require("src.render.Zoom")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local tbd = L.tbd()
  local function where() return ("%s %d,%d"):format(tostring(L.session().map), Player.cellX, Player.cellY) end
  local function go(map, x, y, facing)
    pcall(Map.load, nil, game, map, { x = x, y = y, facing = facing or "down" })
    L.wait(90)
    L.through(function() return true end)
  end
  local function readAloud() -- press A, leave each page up long enough to read, then go on
    L.lines()
    L.tap("a")
    for _ = 1, 8 do
      L.through(function() return (Message.isOpen() and not Message.isTyping()) or not L.busy() end, "a", 600, true)
      if not Message.isOpen() then break end
      L.wait(70)
      L.tap("a")
      L.wait(10)
    end
    L.through(function() return true end)
    return L.lines()
  end
  Flags.setVar(Space.store, nil, 16524, 2) -- starter received: the town's west exit is open
  tbd.DayNight.override = 12

  ------------------------------------------------------------ 1: out of the door, the town, Silver
  L.clip("1-town")
  L.wait(150)
  L.walk("down", 2)
  for _ = 1, 200 do
    if L.session().map ~= tbd.ROOM then break end
    game.input.state.down = true
    L.wait(1)
  end
  game.input.state.down = false
  L.through(function() return true end)
  L.wait(150) -- the town's name, the song's opening
  L.check(L.session().map == "FR_NEW_BARK_TOWN" and ModAudio.playing() == "TBD_NEW_BARK_TOWN", "1: New Bark Town and its song: " .. where())
  L.walk("down", 3)
  L.walk("left", 4)
  L.face("up")
  L.check(L.said(readAloud(), "NEW BARK TOWN"), "1: the town sign")
  L.walk("left", 1)
  L.walk("up", 3)
  L.walk("left", 7)
  L.walk("up", 1)
  L.face("up")
  L.check(L.said(readAloud(), "What are you staring at?"), "1: Silver")
  L.wait(30)
  L.clipEnd()

  ------------------------------------------------------------ 2: west onto Route 29
  L.clip("2-onto-route29")
  L.walk("down", 1)
  L.walk("left", 8)
  L.check(L.session().map == "FR_ROUTE29" and ModAudio.playing() == "TBD_ROUTE29", "2: Route 29 and its song: " .. where())
  L.wait(150)
  L.clipEnd()

  ------------------------------------------------------------ 3 and 5: the same grass by day and by night
  local record29 = tbd.Johto.maps.FR_ROUTE29
  local grass = { length = 0 }
  for y = 0, record29.height - 1 do
    local run = 0
    for x = 30, record29.width - 1 do
      run = record29.blocks[y * record29.width + x + 1] % 1024 == 0x00D and run + 1 or 0
      if run > grass.length then grass = { length = run, x = x - run + 1, y = y } end
    end
  end
  local function flee()
    L.tap("down"); L.wait(6); L.tap("right"); L.wait(6); L.tap("a")
    L.through(function() return not Battle.isActive() end, "a", 2000, true)
    L.through(function() return true end)
  end
  -- Walk the grass until something appears. Each try is its own clip; the try in which the
  -- wanted Pokemon appears is the one kept (the others were other Pokemon of that time of day).
  local function grassWalk(hour, want, never, label)
    tbd.DayNight.override = hour
    for try = 1, 25 do
      go("FR_ROUTE29", grass.x + 1, grass.y, "right")
      local name = ("%s-try%02d"):format(label, try)
      L.clip(name)
      L.wait(60)
      local met
      for _ = 1, 40 do
        for _, direction in ipairs({ "right", "left" }) do
          game.input.state[direction] = true
          for _ = 1, 48 do
            L.wait(1)
            if Battle.isActive() then break end
          end
          game.input.state[direction] = false
          if Battle.isActive() then break end
        end
        if Battle.isActive() then
          L.toCommand()
          met = State.displayName(Battle.getState().enemy)
          break
        end
      end
      L.wait(90)
      L.clipEnd()
      L.check(met ~= never, ("%s: met %s at %d:00"):format(label, tostring(met), hour))
      flee()
      if met == want then
        L.note(("USE %s %s"):format(label, name))
        return true
      end
    end
    return L.check(false, label .. ": the wanted Pokemon appeared")
  end
  grassWalk(12, "SENTRET", "HOOTHOOT", "3-day")

  ------------------------------------------------------------ 4: the camera pulled back at the seam
  tbd.DayNight.override = 12
  go("FR_NEW_BARK_TOWN", 7, 8, "left")
  Zoom.offset = -2
  L.wait(30)
  L.clip("4-wide")
  L.wait(60)
  L.walk("left", 14)
  L.wait(60)
  L.walk("right", 14)
  L.wait(60)
  L.clipEnd()
  Zoom.offset = 0

  ------------------------------------------------------------ 5: evening comes on, then the night walk
  go("FR_NEW_BARK_TOWN", 10, 9, "down")
  L.clip("5-evening")
  for frame = 0, 360 do -- from 16:00 to 22:00 in six seconds
    tbd.DayNight.override = 16 + frame / 60
    L.wait(1)
  end
  L.wait(60)
  L.clipEnd()
  grassWalk(22, "HOOTHOOT", "SENTRET", "6-night")

  ------------------------------------------------------------ 7: back east and home
  tbd.DayNight.override = 12
  go("FR_ROUTE29", 54, 12, "right")
  L.clip("7-home")
  L.walk("right", 6)
  L.check(L.session().map == "FR_NEW_BARK_TOWN", "7: back in New Bark Town: " .. where())
  L.wait(60)
  L.walk("right", 14)
  L.check(Player.cellX == 14 and Player.cellY == 8, "7: below the door of Gold's house: " .. where())
  game.input.state.up = true
  for _ = 1, 200 do
    if L.session().map == tbd.ROOM then break end
    L.wait(1)
  end
  game.input.state.up = false
  L.through(function() return true end)
  L.wait(120)
  L.check(L.session().map == tbd.ROOM, "7: through the door, home: " .. where())
  L.clipEnd()

  ------------------------------------------------------------ 8: the two arrangements of the town's song
  go("FR_NEW_BARK_TOWN", 10, 9, "down")
  L.wait(120)
  L.clip("8-music")
  L.wait(420) -- PokemonTBD's arrangement
  L.tap("start")
  L.wait(40)
  local row
  for i, entry in ipairs(StartMenu.ENTRIES) do if entry.id == "tbd_music" then row = i end end
  for _ = 1, 12 do
    if StartMenu.cursor == row then break end
    L.tap("down"); L.wait(8)
  end
  L.wait(30)
  L.tap("a")
  L.wait(60)
  L.check(ModAudio.playing() == "HGSS_NEW_BARK_TOWN", "8: HeartGold's arrangement: " .. tostring(ModAudio.playing()))
  L.wait(600)
  L.clipEnd()
  tbd.setMusic("TBD")

  ------------------------------------------------------------ 9: the portraits
  local Trainers = require("src.core.game3.scripting.trainers")
  local Bridge = require("src.core.game3.battle_bridge")
  go(tbd.ROOM, 7, 6, "up")
  for _, case in ipairs({ { 985, "9a-max" }, { 1069, "9b-dori" }, { 1070, "9c-andrew" } }) do
    tbd.Portraits.enabled = true
    L.lines()
    L.clip(case[2])
    Bridge.start(nil, game, Trainers.foeFromId(case[1]), { wild = false, trainerId = case[1], noWhiteout = true })
    for _ = 1, 900 do
      local stage = Anim.stage and Anim.stage()
      local trainer = stage and stage.trainer and stage.trainer.enemy
      if Battle.isActive() and trainer and trainer.visible and (trainer.ox or 0) == 0 and L.said(L.lines(), "would like to battle") then break end
      L.wait(1)
    end
    L.wait(120)
    L.clipEnd()
    Battle.abort("win")
    L.through(function() return not Battle.isActive() end, "a", 3000, true)
    L.through(function() return true end)
    L.wait(30)
  end
  L.finish()
end
