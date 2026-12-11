-- A clip with its sound (rec.lua): a few seconds in the Pokemon Center, out of
-- the door into New Bark Town, a bump into a wall, the town sign, west onto Route 29 and a few steps back.
-- Run: recomp/run.sh rectest
--      recomp/mix.py .tbd/recomp/rectest/frames-rectest
--      recomp/clip.py clip .tbd/recomp/rectest/frames-rectest .tbd/clips/rectest
local record = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/rec.lua")
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "rectest")
  record(game, L)
  if not L.boot("new") then return L.finish() end
  local Player = require("src.core.game3.player")
  local ModAudio = require("src.core.game3.mod_audio")
  local Message = require("src.ui.game3.message")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local tbd = L.tbd()
  local function where() return ("%s %d,%d"):format(tostring(L.session().map), Player.cellX, Player.cellY) end
  Flags.setVar(Space.store, nil, 16524, 2) -- starter received: the town's west exit is open

  L.clip("rectest")
  L.wait(240) -- the Pokemon Center's music

  L.walk("down", 2)
  for _ = 1, 200 do -- the exit mat: keep walking down to leave
    if L.session().map ~= tbd.ROOM then break end
    game.input.state.down = true
    L.wait(1)
  end
  game.input.state.down = false
  L.through(function() return true end)
  L.wait(90)
  L.check(L.session().map == "FR_NEW_BARK_TOWN", "out of the door into New Bark Town: " .. where())
  L.check(ModAudio.playing() == "TBD_NEW_BARK_TOWN", "New Bark Town's song is playing: " .. tostring(ModAudio.playing()))

  -- Into the wall of Gold's house (the bump sound).
  L.walk("right", 1)
  L.face("up")
  game.input.state.up = true
  L.wait(40)
  game.input.state.up = false
  L.wait(20)
  L.walk("left", 1)

  -- The town sign at 10,10, read from below.
  L.walk("down", 3)
  L.walk("left", 4)
  L.face("up")
  L.lines()
  L.tap("a")
  L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 300, true)
  L.wait(60) -- the first page stays up for a second
  L.through(function() return true end)
  L.check(L.said(L.lines(), "NEW BARK TOWN"), "the town sign")

  -- West along the lane (y 8) onto Route 29, and a few steps back.
  L.walk("left", 1)
  L.walk("up", 3)
  L.walk("left", 12)
  L.check(L.session().map == "FR_ROUTE29", "walked onto Route 29: " .. where())
  L.walk("left", 5)
  L.check(ModAudio.playing() == "TBD_ROUTE29", "Route 29's song is playing: " .. tostring(ModAudio.playing()))
  L.wait(120)
  L.walk("right", 3)
  L.wait(60)
  L.finish()
end
