-- The team's history (native/mod/parts/history.lua): what a Pokemon lived through is
-- recorded, stays with it, and comes back at the Reclamation.
--   record      `scenario violetcity`: FALKNER is beaten in his Gym; the record; save
--   kept        continue: the record is still there
--   homecoming  `scenario reclamation` (the test team with its sample life): each stolen
--               Pokemon remembers once when it refuses; the homecoming; everything is
--               returned as before. Recorded with sound. The battle is shortened.
-- phases: record kept homecoming
local root, phase = os.getenv("TBD_ROOT"), os.getenv("TBD_PHASE")
local record = phase == "homecoming" and dofile(root .. "/native/drivers/rec.lua") or nil

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "experience_history-" .. phase)
  if record then record(game, L) end
  local Battle = require("src.core.game3.battle")
  local Storage = require("src.core.game3.storage")

  local function told(mon)
    local out = {}
    for _, w in ipairs(mon.life and mon.life.won or {}) do out[#out + 1] = w.who .. (w.last and "*" or "") end
    return ("%d foes; %s"):format(mon.life and mon.life.foes or 0, table.concat(out, ","))
  end

  if phase == "record" then
    if not L.startScenario("violetcity") then return L.finish() end
    local Map = require("src.core.game3.map")
    Map.load(nil, game, "FR_VIOLET_CITY_GYM", { x = 5, y = 3, facing = "up" })
    L.settle()
    L.goTo(5, 2)
    L.face("up")
    L.tap("a")
    L.through(function() return Battle.isActive() end, "a", 3000, true)
    L.winBattle()
    L.through(function() return not L.busy() end, "a", 6000)
    L.settle()
    local foes, blow = 0, nil
    for _, mon in ipairs(L.session().party) do
      L.note(mon.species .. ": " .. told(mon))
      foes = foes + (mon.life and mon.life.foes or 0)
      for _, w in ipairs(mon.life and mon.life.won or {}) do if w.who == "FALKNER" and w.last then blow = mon end end
    end
    L.check(foes == 2, "FALKNER's two Pokemon are counted: " .. foes)
    L.check(blow ~= nil, "the last blow on FALKNER is remembered")
    L.saveGame()
    return L.finish()
  end

  if phase == "kept" then
    if not L.boot("continue") then return L.finish() end
    local found
    for _, mon in ipairs(L.session().party) do if told(mon) == "2 foes; FALKNER*" then found = true end end
    L.check(found, "the record survived the save")
    return L.finish()
  end

  if not L.startScenario("reclamation") then return L.finish() end
  local sess, tbd = L.session(), L.tbd()
  local ctx, history = tbd.ctx, tbd.history
  local party = ctx.state().stolen.party
  for i, mon in ipairs(party) do L.note(i .. ": " .. table.concat(history.lines(mon), " | ")) end
  L.goTo(10, 9); L.step("up")
  L.through(function() return Battle.isActive() end, "a", 4000, true)
  L.toCommand()
  L.clip("history")
  tbd.forceRefusal = true
  L.useMove(3)
  L.toCommand()
  tbd.forceRefusal = false
  L.shot("01-after-refusal.png")
  L.clipPause()
  for _ = 1, 80 do
    if not L.toCommand() then break end
    L.foeToOneHp(); L.healPlayer(); L.useMove(3)
  end
  tbd.forceRefusal = nil
  local said = L.lines()
  L.check(L.said(said, "It remembers beating"), "a stolen Pokemon says what it remembers")
  L.untilText("In my own GYM")
  L.untilText("That is an order")
  L.clipResume()
  for _ = 1, 600 do if history.active then break end L.wait(20); if not history.active then L.tap("a") end end
  L.check(history.active, "the homecoming plays")
  local n = 1
  while history.active do
    local f = history.timer % 264
    if f == 20 or f == 200 then n = n + 1; L.shot(("%02d-home-%d.png"):format(n, history.timer)) end
    L.wait(1)
  end
  L.untilText("came home")
  L.shot("30-came-home.png")
  L.through(function() return ctx.var("VAR_RECLAMATION_SCENE") == 3 and not L.busy() end, "a", 12000)
  L.clipEnd()
  L.check(Storage.countTotalMons(sess.storage) == 9 and not ctx.flag("FLAG_LOCKOUT_ACTIVE"), "everything is returned as before")
  L.finish()
end
