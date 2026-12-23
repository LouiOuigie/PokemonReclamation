-- scene: rainbow-wing (PROF. OAK gives the RAINBOW WING; the Tin Tower opens; HO-OH on the roof)
-- Starts: scenario rainbowwing (OAK's lab, POKeMON Johto done, the credits rolled), then
-- scenario hooh (outside the Tin Tower with the WING).
--   oak:    OAK is talked to: the WING, his words; talked to again, the reminder.
--   climb:  in by the tower's door, the WISE TRIO, then every floor to the roof on foot: the warp panels,
--           the ladders and the one-way gaps of the route tools/tests/check_tin_tower.py prints.
--   hooh:   HO-OH's scene three times: run from (back the next time), knocked out (gone, with
--           OAK's words for that), and, the flag cleared as a LEAGUE win clears it, caught.
-- Does not cover: the League win itself that brings HO-OH back (the flag is cleared by hand).
-- Cheats: the catch is reached by a new game placed on 9F; OAK is asked in new games with the flag set; the foe's HP
-- is set to 1 to knock it out; the catch is made with a MASTER BALL.
-- Run: tools/native.py run scene_rainbow_wing    pictures: tools/native.py sheet .tbd/native/scene_rainbow_wing
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Battle = require("src.core.game3.battle")
  local Message = require("src.ui.game3.message")
  local Map = require("src.core.game3.map")
  local Bag = require("src.core.game3.bag")
  local BagMenu = require("src.ui.game3.bag_menu")
  local Ui = require("src.core.game3.battle.ui")
  local Pokemon = require("src.core.game3.pokemon")
  local shots = 0
  local function shot(name) shots = shots + 1 L.shot(("%02d-%s.png"):format(shots, name)) end

  if not L.startScenario("rainbowwing") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  local function flag(name) return ctx.flag(name) and true or false end
  local function on(map) local have, want = tostring(game.session.map):upper():gsub("^FR_", ""):gsub("_", ""), map:upper():gsub("_", "")
    return have == want
  end
  local function objectAt(x, y)
    for _, o in pairs(Objects._byId) do
      if o.cellX == x and o.cellY == y and not o.hidden and o.visible ~= false then return o end
    end
  end
  local function talk()
    L.wait(10)
    L.tap("a")
    L.wait(12)
  end
  local function play(tag, beats, stop)
    return L.playScene(shot, tag, stop or function() return not L.event() end, beats)
  end

  ---------------------------------------------------------------- OAK
  L.check(objectAt(6, 3) ~= nil, "OAK is at his place")
  L.goTo(6, 4)
  L.face("up")
  shot("oak")
  talk()
  local showing = 0
  local said = play("wing", { { "received", function()
    if Message.isOpen() and tostring(Message.currentPage() or ""):find("received the RAINBOW", 1, true) then showing = showing + 1 end
    return showing > 100
  end } })
  L.saidInOrder(said, { "Come in, come in", "An old man in PEWTER", "I need look no further",
    "received the RAINBOW WING", "it fell from HO-OH", "that climb" }, "OAK gives the WING")
  L.check(flag("FLAG_RECEIVED_RAINBOW_WING"), "the tower's flag is set")
  L.check(Bag.get(L.session().bag, ctx.item("RAINBOW_WING")) == 1, "the WING is in the bag")
  talk()
  said = play("reminder")
  L.check(L.said(said, "Have you been to the TIN TOWER"), "talked to again: the reminder")

  ---------------------------------------------------------------- the climb
  L.restartScenario("hooh")
  L.check(flag("FLAG_RECEIVED_RAINBOW_WING"), "the hooh start has the WING")
  shot("outside")
  L.goTo(36, 7)
  L.step("up")
  L.settle()
  L.check(on("TinTower_1F"), "the tower's door leads in: " .. L.where())
  shot("tower-1f")
  -- The WISE TRIO: each has words for the WING's bearer.
  L.step("up") -- off the door mat, where the route starts
  for i, sage in ipairs({ { 5, 10 }, { 11, 12 }, { 14, 7 } }) do
    L.repel()
    L.goTo(sage[1], sage[2])
    L.face("up")
    talk()
    said = play("sage" .. i)
    L.check(#said > 0, "sage " .. i .. " speaks")
    for _, line in ipairs(said) do L.note("sage " .. i .. ": " .. line:gsub("\n", " / ")) end
  end
  L.goTo(9, 14)
  local route = {
    { to = "TIN_TOWER_2F", walk = "r2 u1 r4 u8 l1 u2 l4 u1" },
    { to = "TIN_TOWER_3F", walk = "r1 d7 l1 d5" },
    { to = "TIN_TOWER_4F", walk = "r1 u2 r5 u4 l5 d1 l3 u1 l5 u4 r13 u2" },
    { to = "TIN_TOWER_5F", walk = "l1 d2 l4 d5 l3 u3 l6 u2" },
    { to = "TIN_TOWER_6F", walk = "r1 u4 r7 d2 l5 d6 r1 d4 r4 d2 r1 d1" },
    { to = "TIN_TOWER_7F", walk = "u7 r5 u7 l14 d7 r1 d1" },
    { to = "TIN_TOWER_8F", walk = "u6 r4 u1 r8 d10 l5 d3" },
    { to = "TIN_TOWER_9F", walk = "d6" },
    { to = "TIN_TOWER_8F", walk = "l8 d1 l2 d1" },
    { to = "TIN_TOWER_9F", walk = "u4 l6" },
    { to = "TIN_TOWER_ROOF", walk = "l1 d2 l4" },
    { to = nil, walk = "l1 u3" },
  }
  -- "r2" is two cells right; a gap is one press that moves two.
  local DIR = { u = "up", d = "down", l = "left", r = "right" }
  for floor, leg in ipairs(route) do
    local from = game.session.map
    local ok = true
    for letter, n in leg.walk:gmatch("(%a)(%d+)") do
      local cells, tries = tonumber(n), 0
      while cells > 0 and ok do
        local x, y, map = Player.cellX, Player.cellY, game.session.map
        L.repel()
        L.step(DIR[letter])
        L.settle()
        if game.session.map ~= map then
          cells = 0
        else
          local moved = math.abs(Player.cellX - x) + math.abs(Player.cellY - y)
          if moved == 2 then L.note("floor " .. floor .. ": hopped a gap at " .. L.where()) end
          cells = cells - moved
          tries = moved == 0 and tries + 1 or 0
          if tries > 3 then ok = false end
        end
      end
      if not ok or L.event() then break end
    end
    if leg.to then
      ok = ok and on((leg.to:gsub("TIN_TOWER_", "TinTower"):gsub("ROOF", "Roof")))
      if not L.check(ok, ("leg %d reaches %s: at %s"):format(floor, leg.to, L.where())) then shot("stuck-climb") return L.finish() end
      shot("floor-" .. floor)
    end
  end

  ---------------------------------------------------------------- HO-OH
  local function arrives(tag)
    local before = L.lines()
    local said = L.playScene(shot, tag, function() return Battle.isActive() end, {
      { "descends", function() return objectAt(8, 4) ~= nil or objectAt(9, 4) ~= nil end },
    }, true)
    L.check(L.said(said, "Shaoooh"), tag .. ": HO-OH cries")
    if not L.check(L.toCommand(), tag .. ": the battle") then return false end
    local st = Battle.getState()
    local mon = st.enemy.mon
    L.check(mon.species == C.species.SPECIES_HO_OH and mon.level == 70, tag .. ": HO-OH, level 70")
    L.check((mon.heldItem or mon.item) == ctx.item("SACRED_ASH"), tag .. ": holding the SACRED ASH")
    shot(tag .. "-battle")
    return true
  end
  -- From the roof's warp tile: up the ridge.
  local function ridge()
    L.step("left")
    for _ = 1, 4 do if L.event() then break end L.step("up") end
  end
  -- Down the ladder and up again, on foot: the roof is entered anew.
  local function revisit()
    local function leave()
      local map = game.session.map
      for _, direction in ipairs({ "down", "left", "right", "up" }) do
        L.repel()
        if L.step(direction) then L.settle() return game.session.map == map and direction end
      end
    end
    if on("TinTower_Roof") then
      L.repel()
      L.check(L.goTo(9, 13) == "map", "down from the roof: " .. L.where())
      L.settle()
    end
    local went = leave()
    local back = { down = "up", up = "down", left = "right", right = "left" }
    if went then L.step(back[went]) L.settle() end
    L.check(on("TinTower_Roof"), "up again: " .. L.where())
  end
  ridge()
  L.check(L.event(), "the ridge starts the scene: " .. L.where())
  local function after(tag)
    local said = L.playScene(shot, tag, function() return not L.event() end)
    return said
  end
  if arrives("run") then
    L.healPlayer()
    for _ = 1, 40 do
      if not Battle.isActive() then break end
      if L.atCommand() then
        L.healPlayer()
        L.tap("right") L.wait(6) L.tap("down") L.wait(6) L.tap("a")
      else
        L.tap("a")
      end
      L.wait(20)
    end
    said = after("ran")
    L.check(L.said(said, "flew away"), "run from: it flies away")
    L.check(not flag("FLAG_FOUGHT_HO_OH") and not flag("FLAG_HO_OH_FLEW_AWAY"), "run from: neither flag")
    L.check(objectAt(8, 8) == nil and objectAt(9, 8) == nil and objectAt(9, 2) == nil and objectAt(8, 2) == nil, "and it is off the roof")
    shot("ran-after")
  end
  revisit()
  ridge()
  if L.check(L.event(), "run from: the next climb meets it again") and arrives("knockout") then
    L.winBattle()
    said = after("won")
    L.check(L.said(said, "flew away"), "knocked out: it flies away")
    L.check(flag("FLAG_HO_OH_FLEW_AWAY") and not flag("FLAG_FOUGHT_HO_OH"), "knocked out: flew away, not fought")
    shot("won-after")
  end
  revisit()
  ridge()
  L.check(not L.event() and objectAt(9, 2) == nil, "knocked out: the roof is empty")
  shot("empty-roof")
  -- OAK's words for it, from a new game at his side with the same flags
  local function askOak(tag, state)
    L.restartScenario("rainbowwing")
    ctx.setFlag("FLAG_RECEIVED_RAINBOW_WING", true)
    ctx.setFlag(state, true)
    L.goTo(6, 4)
    L.face("up")
    talk()
    return (play(tag))
  end
  -- back up the tower for the catch
  local function toRoof()
    L.restartScenario("hooh")
    Map.load(nil, game, "FR_TIN_TOWER_9F", { x = 12, y = 7, facing = "left" })
    L.wait(60)
    for letter, n in route[#route - 1].walk:gmatch("(%a)(%d+)") do
      for _ = 1, tonumber(n) do
        if on("TinTower_Roof") then break end
        L.repel() L.step(DIR[letter]) L.settle()
      end
    end
    L.check(on("TinTower_Roof"), "on the roof: " .. L.where())
  end
  said = askOak("oak-flew", "FLAG_HO_OH_FLEW_AWAY")
  L.check(L.said(said, "So HO-OH flew off"), "OAK, after it flew off")
  toRoof() -- a new game: the flag is clear, as after a LEAGUE win
  -- the MASTER BALL alone in its pocket
  Bag.remove(L.session().bag, ctx.item("ULTRA_BALL"), Bag.get(L.session().bag, ctx.item("ULTRA_BALL")))
  Bag.add(L.session().bag, ctx.item("MASTER_BALL"), 1)
  ridge()
  if L.check(L.event(), "the flag cleared: it is back") and arrives("catch") then
    for _ = 1, 4 do
      if Ui._menuIndex == 2 then break end
      L.tap(Ui._menuIndex % 2 == 1 and "right" or "up")
      L.wait(6)
    end
    L.tap("a")
    for _ = 1, 200 do if BagMenu.isOpen() and not L.busy() then break end L.wait(1) end
    L.wait(30)
    for _ = 1, 6 do
      if BagMenu.currentPocket() == "POKE_BALLS" then break end
      L.tap("right")
      L.wait(40)
    end
    shot("ball-pocket")
    L.tap("a") L.wait(20) L.tap("a") L.wait(20)
    -- the catch, the POKéDEX page and the nickname question: B answers each (NO to a nickname)
    local said = {}
    for f = 1, 6000 do
      for _, line in ipairs(L.lines()) do said[#said + 1] = line end
      if not Battle.isActive() then break end
      if f % 30 == 0 then L.tap("b") else L.wait(1) end
      if f % 400 == 0 and f <= 1600 then shot("catching") end
    end
    L.settle(900)
    L.check(not Battle.isActive(), "the battle ended")
    L.check(L.said(said, "caught"), "HO-OH was caught")
    L.check(flag("FLAG_FOUGHT_HO_OH"), "caught: fought")
    local found
    for _, mon in ipairs(L.session().party) do if mon.species == C.species.SPECIES_HO_OH then found = mon end end
    -- the team is full: it is in the PC's boxes
    for _, box in pairs(L.session().storage.boxes) do
      for _, mon in pairs(box.mons) do if mon.species == C.species.SPECIES_HO_OH then found = mon end end
    end
    L.check(found and found.level == 70, "HO-OH, level 70, is the player's (" .. #L.session().party .. " in the team)")
    shot("caught-after")
  end
  revisit()
  ridge()
  L.check(not L.event() and objectAt(9, 2) == nil, "caught: the roof stays empty")
  said = askOak("oak-caught", "FLAG_FOUGHT_HO_OH")
  L.check(L.said(said, "HO-OH itself chose you"), "OAK, after it was caught")
  L.finish()
end
