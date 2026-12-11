-- Full-resolution trainer portraits. The ROM hack shrinks the project owner's
-- pictures of Max, Dori and Andrew to 64x64 in 16 colours, because that is what
-- the GBA draws. The native engine also composes the battle at 240x160, but
-- shows it in a larger window, so the full picture can be laid over the
-- portrait's place at the window's resolution.

local Portraits = {}

Portraits.enabled = true -- false shows the ROM's 64x64 portraits (and is how the two are compared)

-- `byTrainer`: trainer id -> name of the picture in mods/pokemontbd/portraits/,
-- or { name, pixels = N } for pixel art that is N game pixels a side (a HeartGold
-- portrait is 80): it is drawn pixel for pixel, standing on the frame's bottom
-- edge, instead of being fitted into the 64x64 frame.
function Portraits.install(mod, byTrainer)
  local Battle = require("src.core.game3.battle")
  local Anim = require("src.core.game3.battle.anim")
  local images = {}
  local function image(name)
    if images[name] == nil then
      local ok, loaded = pcall(love.graphics.newImage, "mods/pokemontbd/portraits/" .. name .. ".png")
      images[name] = ok and loaded or false
      if ok then loaded:setFilter("linear", "linear") end
    end
    return images[name]
  end

  -- With the full picture on, the engine's own 64x64 portrait is not drawn.
  local TrainerPic = require("src.core.game3.trainer_pic")
  local front = TrainerPic.front
  TrainerPic.front = function(picId)
    if Portraits.enabled and type(picId) == "string" and picId:find("^mods/pokemontbd/portraits/") then return nil end
    return front(picId)
  end

  mod.hooks:wrap("render.hud", function(next, game, viewport)
    next(game, viewport)
    if not (Portraits.enabled and Battle.isActive()) then return end
    local st = Battle.getState()
    local entry = st and byTrainer[tonumber(st.trainerId)]
    local name = type(entry) == "table" and entry[1] or entry
    local side = type(entry) == "table" and entry.pixels or 64
    local stage = Anim.stage and Anim.stage()
    local trainer = stage and stage.trainer and stage.trainer.enemy
    if not (name and trainer and trainer.visible and image(name)) then return end
    -- The portrait's 64x64 place in the 240x160 picture (battle/ui.lua, draw_enemy_trainer).
    local x = (trainer.x or 176) + (trainer.ox or 0) - side / 2
    local y = 40 + (trainer.oy or 0) + 32 - side
    local pixel = viewport.gameWidth / 240
    local picture = image(name)
    if side ~= 64 then picture:setFilter("nearest", "nearest") end
    love.graphics.setScissor(viewport.gameX, viewport.gameY, viewport.gameWidth, viewport.gameHeight)
    love.graphics.setColor(1, 1, 1, 1)
    love.graphics.draw(picture, viewport.gameX + x * pixel, viewport.gameY + y * pixel, 0,
      side * pixel / picture:getWidth(), side * pixel / picture:getHeight())
    love.graphics.setScissor()
  end)
end

return Portraits
