-- The wider view where New Bark Town meets Route 29: the engine can pull the camera back
-- (keys - and =), which the GBA's 240x160 screen cannot. Run: recomp/run.sh wide
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "wide")
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Zoom = require("src.render.Zoom")
  L.tbd().DayNight.override = 12
  pcall(Map.load, nil, game, "FR_NEW_BARK_TOWN", { x = 1, y = 8, facing = "left" })
  L.wait(90)
  L.note(("zoom offset %s, window scale %s"):format(tostring(Zoom.offset), tostring(Zoom.windowFitScale and Zoom.windowFitScale())))
  L.shot("zoom-0.png")
  for step = 1, 3 do
    L.tap("-")
    game.input.state["-"] = false
    Zoom.offset = -step
    L.wait(40)
    L.note(("after %d steps out: offset %s"):format(step, tostring(Zoom.offset)))
    L.shot(("zoom-%d.png"):format(step))
  end
  Zoom.offset = 0
  L.finish()
end
