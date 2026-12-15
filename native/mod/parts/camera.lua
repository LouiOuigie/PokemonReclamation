-- The wider view. The GBA shows 15 by 10 tiles; the native engine can pull the
-- camera back and show the neighbouring maps too (keys - and =, the mouse wheel,
-- or OPTION > ZOOM; the engine keeps the choice with the options). Nothing of
-- the mod stands in its way: the day and night light covers the whole wide
-- picture, and battles, text boxes and portraits are drawn at their usual size.
-- This part only gives the mod and its drivers one place to ask for it.
return function(mod, ctx)
  local Zoom = require("src.render.Zoom")
  local Camera = {}

  -- steps: 0 is the GBA's view; each step back is one integer scale smaller.
  -- Goes through the engine's own key handler, so it is refused where the keys
  -- are (in a menu, during a script) and stops at the engine's limit.
  function Camera.pullBack(steps)
    local game = ctx.game()
    for _ = 1, 16 do
      local before = Zoom.offset
      if -before == steps then break end
      game:zoomStep(-before < steps and -1 or 1)
      if Zoom.offset == before then break end
    end
    return -Zoom.offset
  end
  function Camera.steps() return -Zoom.offset end

  mod.exports.Camera = Camera
end
