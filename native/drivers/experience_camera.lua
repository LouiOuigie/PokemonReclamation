-- The wider view on the imported game: the camera pulled back on two maps, by day and at
-- night (the light has to cover the whole wide picture), and a battle begun from the wide
-- view (it has to look as it always does). Run: tools/native.py run experience_camera
-- then LOOK: tools/native.py sheet .tbd/native/experience_camera
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/native/drivers/lib.lua")(game, "experience_camera")
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Zoom = require("src.render.Zoom")
  local Party = require("src.core.game3.party")
  local Battle = require("src.core.game3.battle")
  local Bridge = require("src.core.game3.battle_bridge")
  local Trainers = require("src.core.game3.scripting.trainers")
  local tbd = L.tbd()
  local Camera, DayNight, ctx = tbd.Camera, tbd.DayNight, tbd.ctx
  L.check(Camera ~= nil, "the camera part is loaded")
  local sess = L.session()
  sess.party = {}
  Party.giveMon(sess, ctx.species("TYPHLOSION"), 40)

  local taken = 0
  local function shot(name)
    taken = taken + 1
    L.shot(("%02d-%s.png"):format(taken, name))
  end
  local function go(map, x, y, hour)
    DayNight.override = hour
    pcall(Map.load, nil, game, map, { x = x, y = y, facing = "down" })
    L.wait(90)
    return L.check(L.session().map == map, map .. " loaded")
  end

  -- New Bark Town's west edge, where Route 29 begins.
  go("FR_NEW_BARK_TOWN", 3, 8, 12)
  L.note(("window fit scale %s, zoom offset %s"):format(tostring(Zoom.windowFitScale()), tostring(Zoom.offset)))
  shot("newbark-gba-view")
  -- The engine's own key first (as LOVE hands a key press to the game).
  game:keypressed("-")
  L.wait(30)
  L.check(Camera.steps() == 1, "the - key pulls the camera back one step (now " .. Camera.steps() .. ")")
  shot("newbark-key-1")
  game:keypressed("=")
  L.wait(30)
  L.check(Camera.steps() == 0, "the = key brings it back (now " .. Camera.steps() .. ")")
  for steps = 1, 3 do
    L.check(Camera.pullBack(steps) == steps, "pulled back " .. steps)
    L.wait(40)
    shot("newbark-back-" .. steps)
  end
  go("FR_NEW_BARK_TOWN", 3, 8, 22)
  L.wait(40)
  shot("newbark-back-3-night")

  -- Violet City, the widest town of the opening, and Route 32 with its water.
  Camera.pullBack(2)
  go("FR_VIOLET_CITY", 20, 30, 12)
  shot("violet-back-2")
  go("FR_ROUTE_32", 12, 40, 18.5)
  shot("route32-back-2-evening")
  Camera.pullBack(3)
  go("FR_CHERRYGROVE_CITY", 30, 12, 22)
  shot("cherrygrove-back-3-night")

  -- A battle begun from the wide view.
  Camera.pullBack(2)
  go("FR_ROUTE_29", 44, 16, 12)
  local gold
  for name, id in pairs(ctx.C.trainers) do
    local ok, foe = pcall(Trainers.foeFromId, id)
    if ok and type(foe) == "table" and tonumber(foe.trainerPic) == 155 then gold = id break end
  end
  if L.check(gold ~= nil, "a trainer with a HeartGold portrait") then
    L.check(Bridge.start(nil, game, Trainers.foeFromId(gold), { wild = false, trainerId = gold, noWhiteout = true }), "battle started")
    local Anim = require("src.core.game3.battle.anim")
    for _ = 1, 900 do
      local stage = Anim.stage and Anim.stage()
      local trainer = stage and stage.trainer and stage.trainer.enemy
      if Battle.isActive() and trainer and trainer.visible and (trainer.ox or 0) == 0 and L.said(L.lines(), "would like to battle") then break end
      L.wait(1)
    end
    L.wait(70)
    shot("battle-from-wide-view")
    Battle.abort("win")
    L.through(function() return not Battle.isActive() end, "a", 3000, true)
    L.through(function() return true end)
    L.wait(40)
    L.check(Camera.steps() == 2, "the wide view is still on after the battle")
    shot("route29-back-2-after-battle")
  end
  Camera.pullBack(0)
  L.check(Camera.steps() == 0, "back to the GBA's view")
  DayNight.override = nil
  L.finish()
end
