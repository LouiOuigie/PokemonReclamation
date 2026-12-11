-- The portraits of Max, Dori and Andrew as each battle opens: the ROM's 64x64 portrait and
-- the project owner's picture at the window's resolution, for comparing at the size a player
-- sees. Run: recomp/run.sh portraits
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "portraits")
  if not L.boot("new") then return L.finish() end
  local Trainers = require("src.core.game3.scripting.trainers")
  local Bridge = require("src.core.game3.battle_bridge")
  local Battle = require("src.core.game3.battle")
  local Anim = require("src.core.game3.battle.anim")
  local tbd = L.tbd()
  for _, case in ipairs({ { 985, "max" }, { 1069, "dori" }, { 1070, "andrew" } }) do
    for _, full in ipairs({ true, false }) do
      tbd.Portraits.enabled = full
      local ok, why = Bridge.start(nil, game, Trainers.foeFromId(case[1]), { wild = false, trainerId = case[1], noWhiteout = true })
      L.check(ok, ("battle with %s started %s"):format(case[2], tostring(why or "")))
      -- The moment the trainer stands still in the opening, before the first Pokemon.
      local seen = false
      for _ = 1, 900 do
        local stage = Anim.stage and Anim.stage()
        local trainer = stage and stage.trainer and stage.trainer.enemy
        if Battle.isActive() and trainer and trainer.visible and (trainer.ox or 0) == 0 and L.said(L.lines(), "would like to battle") then
          seen = true
          break
        end
        L.wait(1)
      end
      L.wait(70)
      L.check(seen, case[2] .. " stands in the opening")
      L.shot(("%s-%s.png"):format(case[2], full and "full" or "rom64"))
      Battle.abort("win") -- the picture is taken; no need to play the battle
      L.through(function() return not Battle.isActive() end, "a", 3000, true)
      L.through(function() return true end)
      L.wait(30)
    end
  end
  L.finish()
end
