-- Better battle portraits than the GBA can draw. The ROM shows every trainer at
-- 64x64 in 16 colours; the native engine also composes the battle at 240x160
-- but shows it in a larger window, so a picture can be laid over the portrait's
-- place at the window's own resolution (the `render.hud` hook). Two kinds, made
-- by native/gen_art.py (data/portraits.lua, portraits/PIC.png):
--   full   the project owner's own pictures, fitted into the 64x64 frame but
--          drawn with every pixel the window has;
--   pixel  HeartGold's portraits at their own size, pixel for pixel (the ROM
--          shrinks the taller ones to fit 64x64, ADR 0010).
-- A trainer from the imported ROM carries a picture number, so that is the key.
return function(mod, ctx)
  local Battle = require("src.core.game3.battle")
  local Anim = require("src.core.game3.battle.anim")
  local TrainerPic = require("src.core.game3.trainer_pic")
  local byPic = require("mods.pokemontbd.data.portraits")

  local Portraits = { enabled = true } -- false shows the ROM's own 64x64 portraits

  local images = {}
  local function image(pic)
    if images[pic] == nil then
      local picture = love.graphics.newImage("mods/pokemontbd/portraits/" .. pic .. ".png")
      local filter = byPic[pic].kind == "pixel" and "nearest" or "linear"
      picture:setFilter(filter, filter)
      images[pic] = picture
    end
    return images[pic]
  end

  -- The trainer standing on the enemy's side while the battle opens or ends.
  local function standing()
    if not (Portraits.enabled and Battle.isActive()) then return nil end
    local stage = Anim.stage and Anim.stage()
    local trainer = stage and stage.trainer and stage.trainer.enemy
    if trainer and trainer.visible and byPic[tonumber(trainer.picId)] then return trainer end
  end

  -- While the better picture shows, the engine's own 64x64 portrait is not drawn.
  -- Only the battle asks for a picture during a battle, so the Hall of Fame and
  -- the other screens that show a portrait keep the ROM's.
  local front = TrainerPic.front
  TrainerPic.front = function(picId)
    local trainer = standing()
    if trainer and tonumber(picId) == tonumber(trainer.picId) then return nil end
    return front(picId)
  end

  mod.hooks:wrap("render.hud", function(next, game, viewport)
    next(game, viewport)
    local trainer = standing()
    if not trainer then return end
    local pic = tonumber(trainer.picId)
    local entry, picture = byPic[pic], image(pic)
    -- The portrait's 64x64 place in the 240x160 picture is centred on x, with its
    -- bottom edge at y = 72 (battle/ui.lua, draw_enemy_trainer). The picture stands
    -- on that edge; one taller than the room above it (72) stands lower instead of
    -- losing its head off the top of the screen.
    local x = (trainer.x or 176) + (trainer.ox or 0) - entry.width / 2
    local y = math.max(0, 72 - entry.height) + (trainer.oy or 0)
    local pixel = viewport.gameWidth / 240
    love.graphics.push("all")
    love.graphics.setScissor(viewport.gameX, viewport.gameY, viewport.gameWidth, viewport.gameHeight)
    love.graphics.setColor(1, 1, 1, 1)
    love.graphics.draw(picture, viewport.gameX + x * pixel, viewport.gameY + y * pixel, 0,
      entry.width * pixel / picture:getWidth(), entry.height * pixel / picture:getHeight())
    love.graphics.pop()
  end)

  mod.exports.Portraits = Portraits
end
