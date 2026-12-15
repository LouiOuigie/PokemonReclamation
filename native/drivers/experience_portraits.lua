-- The battle portraits as each battle opens, beside the ROM's own 64x64 portrait: the project
-- owner's pictures at the window's resolution, and HeartGold's at their own size.
-- The trainers are found by their picture number, so the driver names nobody.
-- Run: tools/native.py run experience_portraits     then LOOK: tools/native.py sheet .tbd/native/experience_portraits
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/native/drivers/lib.lua")(game, "experience_portraits")
  if not L.boot("new") then return L.finish() end
  local Trainers = require("src.core.game3.scripting.trainers")
  local Bridge = require("src.core.game3.battle_bridge")
  local Battle = require("src.core.game3.battle")
  local Anim = require("src.core.game3.battle.anim")
  local Party = require("src.core.game3.party")
  local Map = require("src.core.game3.map")
  local tbd = L.tbd()
  local ctx, Portraits = tbd.ctx, tbd.Portraits
  local byPic = require("mods.pokemontbd.data.portraits")
  L.check(Portraits ~= nil, "the portraits part is loaded")
  if tbd.DayNight then tbd.DayNight.override = 12 end

  local sess = L.session()
  sess.party = {}
  L.check(Party.giveMon(sess, ctx.species("TYPHLOSION"), 60), "a party to battle with")
  pcall(Map.load, nil, game, "FR_NEW_BARK_TOWN", { x = 10, y = 9, facing = "down" })
  L.wait(90)

  -- The first trainer of the ROM that wears each picture.
  local trainerFor = {}
  local ids = {}
  for _, id in pairs(ctx.C.trainers) do ids[#ids + 1] = id end
  table.sort(ids)
  for _, id in ipairs(ids) do
    local ok, foe = pcall(Trainers.foeFromId, id)
    local pic = ok and type(foe) == "table" and tonumber(foe.trainerPic)
    if pic and byPic[pic] and not trainerFor[pic] then trainerFor[pic] = id end
  end
  local pics = {}
  for pic in pairs(byPic) do pics[#pics + 1] = pic end
  table.sort(pics)

  local taken = 0
  for _, pic in ipairs(pics) do
    local id = trainerFor[pic]
    if L.check(id ~= nil, ("picture %d is worn by a trainer of the ROM (%s)"):format(pic, tostring(id))) then
      for _, better in ipairs({ false, true }) do
        Portraits.enabled = better
        local ok, why = Bridge.start(nil, game, Trainers.foeFromId(id), { wild = false, trainerId = id, noWhiteout = true })
        L.check(ok, ("battle with trainer %d started %s"):format(id, tostring(why or "")))
        -- The moment the trainer stands still in the opening, before the first Pokemon.
        local seen = false
        for _ = 1, 900 do
          local stage = Anim.stage and Anim.stage()
          local trainer = stage and stage.trainer and stage.trainer.enemy
          if Battle.isActive() and trainer and trainer.visible and (trainer.ox or 0) == 0 and L.said(L.lines(), "would like to battle") then
            seen = true
            L.check(tonumber(trainer.picId) == pic, ("trainer %d wears picture %d"):format(id, pic))
            break
          end
          L.wait(1)
        end
        L.wait(70)
        L.check(seen, ("trainer %d stands in the opening"):format(id))
        taken = taken + 1
        L.shot(("%02d-pic%d-%s.png"):format(taken, pic, better and (byPic[pic].kind == "full" and "full" or "own-size") or "rom64"))
        Battle.abort("win") -- the picture is taken; no need to play the battle
        L.through(function() return not Battle.isActive() end, "a", 3000, true)
        L.through(function() return true end)
        L.wait(30)
      end
    end
  end
  Portraits.enabled = true
  L.finish()
end
