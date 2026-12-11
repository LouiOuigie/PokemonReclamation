-- One look at "which source suits a Gen III picture", at the size a player sees:
--   Silver beside the lab: PokemonTBD's sprite (redrawn at FireRed's 16x32) and Crystal's own
--   rival sprite scaled up 2x, with a FireRed townsperson near them;
--   Chuck as his battle opens: the ROM's portrait (HeartGold's, shrunk to 64x64) and
--   HeartGold's at its own 80x80.
-- Run: recomp/run.sh art
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "art")
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Battle = require("src.core.game3.battle")
  local Anim = require("src.core.game3.battle.anim")
  local tbd = L.tbd()
  tbd.DayNight.override = 12

  pcall(Map.load, nil, game, "FR_NEW_BARK_TOWN", { x = 3, y = 8, facing = "up" })
  L.wait(90)
  local id = tbd.world:spawnNpc("FR_NEW_BARK_TOWN", { x = 4, y = 7, facing = "down", sprite = "TBD_SILVER_CRYSTAL" })
  L.check(id ~= nil, "Crystal's rival sprite stands beside PokemonTBD's Silver")
  L.wait(30)
  L.shot("silver-sprites.png")

  for _, full in ipairs({ false, true }) do
    tbd.Portraits.enabled = full
    local Trainers = require("src.core.game3.scripting.trainers")
    local ok = require("src.core.game3.battle_bridge").start(nil, game, Trainers.foeFromId(1002),
      { wild = false, trainerId = 1002, noWhiteout = true })
    L.check(ok, "battle with Chuck started")
    for _ = 1, 900 do
      local stage = Anim.stage and Anim.stage()
      local trainer = stage and stage.trainer and stage.trainer.enemy
      if Battle.isActive() and trainer and trainer.visible and (trainer.ox or 0) == 0 and L.said(L.lines(), "would like to battle") then break end
      L.wait(1)
    end
    L.wait(70)
    L.shot(full and "chuck-hgss-80.png" or "chuck-rom-64.png")
    Battle.abort("win")
    L.through(function() return not Battle.isActive() end, "a", 3000, true)
    L.through(function() return true end)
    L.wait(30)
  end
  L.finish()
end
