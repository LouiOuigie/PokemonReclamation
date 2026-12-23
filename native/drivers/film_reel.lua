-- Footage for the gameplay reel, at real speed with sound:
--   town    a walk through New Bark Town while the clock runs from noon to night
--   dori    the opening of DORI's battle in the project owner's full picture
-- Run: tools/native.py run film_reel --speed 1
--      then tools/native.py film OUT.mp4 'card:...' .tbd/native/film_reel/frames-town ...
-- phases: town dori
local root, phase = os.getenv("TBD_ROOT"), os.getenv("TBD_PHASE")
local record = dofile(root .. "/native/drivers/rec.lua")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "film_reel")
  record(game, L)
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Party = require("src.core.game3.party")
  local tbd = L.tbd()
  local ctx = tbd.ctx
  local sess = L.session()
  sess.party = {}
  Party.giveMon(sess, ctx.species("TYPHLOSION"), 60)
  tbd.DayNight.override = 12
  Map.load(nil, game, "FR_NEW_BARK_TOWN", { x = 10, y = 9, facing = "down" })
  L.wait(120)

  if phase == "town" then
    L.clip("town")
    -- Back and forth in front of the houses; four seconds of noon, then a day in 14 seconds.
    local frame = 0
    ctx.onFrame(function()
      frame = frame + 1
      tbd.DayNight.override = 12 + 10 * math.max(0, math.min(1, (frame - 240) / 840))
    end)
    for _, target in ipairs({ { 14, 9 }, { 11, 9 }, { 14, 9 }, { 11, 9 }, { 14, 9 }, { 11, 9 } }) do
      L.goTo(target[1], target[2])
      L.wait(20)
    end
    while frame < 1260 do L.wait(1) end
    L.shot("01-town-night.png")
    L.clipEnd()
    L.check(tbd.DayNight.override == 22, "the clock ran to night")
    return L.finish()
  end

  local Trainers = require("src.core.game3.scripting.trainers")
  local Bridge = require("src.core.game3.battle_bridge")
  local id = ctx.C.trainers.TRAINER_ELITE_FOUR_DORI
  L.check(id ~= nil, "DORI is a trainer of the ROM")
  L.clip("dori")
  L.check(Bridge.start(nil, game, Trainers.foeFromId(id), { wild = false, trainerId = id, noWhiteout = true }), "the battle starts")
  L.toCommand()
  L.wait(60)
  L.shot("02-dori-command.png")
  L.clipEnd()
  L.finish()
end
