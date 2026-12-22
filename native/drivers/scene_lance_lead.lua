-- scene: lance-lead (LANCE's lead-in after the Johto League, and the flight to Mahogany)
-- Starts: progression from the Johto Hall of Fame in the same save. The League is played first
-- with scene_johto_league's steps (shortened, unchecked but for what keeps the run honest).
--   lead:   out of the Hall of Fame at 4,4: LANCE walks up, his words, NO to the flight, he
--           waits; spoken to again (NO); the attendant still asks nothing; SAVE.
--   flight: CONTINUE; LANCE is still there; YES: the DRAGONITE's cry, MAHOGANY TOWN at 11,8;
--           then on foot into the shop and down its stairs into the hideout, where this driver
--           stops (the hideout is the Reclamation's driver's).
-- Does not cover: MAX (scene_reclamation's), and hearing the cry.
-- Run: tools/native.py run scene_lance_lead    pictures: tools/native.py sheet .tbd/native/scene_lance_lead
-- phases: lead flight
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")
_G.TBD_LEAGUE_LIBRARY = true
local league = dofile(root .. "/native/drivers/scene_johto_league.lua")
_G.TBD_LEAGUE_LIBRARY = nil

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_lance_lead-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Audio = require("src.core.game3.audio")
  local shots = 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%d%02d-%s.png"):format(phase == "lead" and 1 or 2, shots, name))
  end
  local function at(map, x, y) return L.session().map == map and (not x or (Player.cellX == x and Player.cellY == y)) end
  local function spot(id) local eo = Objects.find(id) return eo and ("%d,%d %s"):format(eo.cellX, eo.cellY, tostring(eo.facing)) or "nobody" end
  local function done() return L.through(function() return not L.busy() end, "a") end
  local CENTER, LANCE = "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 10
  local FOUND = { "LANCE: LOUIE! The CHAMPION of JOHTO!", "Forgive me. I should have been here to see it.",
    "I was hunting. Since the RADIO TOWER I have followed MAX, and", "now I have found him.",
    "He went back to the hideout under MAHOGANY's shop. He sits in", "GIOVANNI's old office with your", "POKéMON.",
    "I could go in myself. But they are your team. I think only you", "can bring them home.",
    "My DRAGONITE can carry you to MAHOGANY TOWN. Shall we go?" }
  local WAITS = { "LANCE: Then heal your team and find me here. Remember, you will", "face a CHAMPION's POKéMON." }
  -- A to the question, answered by `key`
  local function answer(key, tag)
    L.untilText("Shall we go?", "a", 1500)
    for _ = 1, 200 do if require("src.ui.game3.choice").isOpen() then break end L.wait(1) end
    L.wait(10)
    shot(tag)
    L.tap(key)
  end

  if phase == "lead" then
    if not L.startScenario("league") then return L.finish() end
    local ctx = L.tbd().ctx
    local P = league(game, L, function() end)
    -- the rooms have no healing and EMBER has 25 PP: the party is brought back up between them
    local function rest()
      for _, mon in ipairs(L.session().party) do
        mon.hp, mon.status = mon.maxHp, nil
        for i, max in ipairs(mon.maxPp or {}) do mon.pp[i] = max end
      end
    end
    if not P.throughLeagueDoor(true) then return L.finish() end
    for index = 1, 4 do
      rest()
      if not P.room(index, "win", true) then return L.finish() end
    end
    rest()
    if not P.champion("win", true) then return L.finish() end
    L.lines()
    P.hallOfFame(true)
    L.check(at(CENTER), "out of the Hall of Fame in the Plateau's Pokemon Center: " .. L.where())
    L.untilText("The CHAMPION", "a", 1500)
    shot("lance-found-max")
    L.check(at(CENTER, 4, 4) and Player.facing == "down" and spot(LANCE) == "4,5 up",
      ("LANCE walked two steps up to the player, face to face (player %s %s; LANCE %s)"):format(L.where(), tostring(Player.facing), spot(LANCE)))
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 1, "VAR_RECLAMATION_SCENE is 1 while he talks")
    L.untilText("think only you", "a")
    shot("lance-your-team")
    answer("b", "lance-offer")
    L.untilText("Then heal your team", "a", 600)
    shot("lance-waits")
    done()
    local lines = L.lines()
    L.saidInOrder(lines, FOUND, "LANCE's words, word for word")
    L.saidInOrder(lines, WAITS, "NO: he waits")
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 2 and at(CENTER, 4, 4), "VAR_RECLAMATION_SCENE 2, nobody moved")
    L.tap("a")
    L.untilText("MAX is in GIOVANNI's old", "a", 600)
    shot("lance-again")
    answer("b", "lance-offer-again")
    done()
    lines = L.lines()
    L.saidInOrder(lines, { "LANCE: MAX is in GIOVANNI's old office, in the hideout under", "Shall we go?", WAITS[1] },
      "spoken to again: where MAX is, the offer, NO")
    L.check(not L.event(), "the scene does not start over")
    L.saveGame()
    return L.finish()
  end

  if not L.boot("continue") then return L.finish() end
  L.tbd().DayNight.override = 12
  local ctx = L.tbd().ctx
  L.repel()
  L.wait(60)
  -- The Hall of Fame's "continue somewhere else" bit outlives it, since the game does not reset
  -- after the Johto League: this CONTINUE starts in front of the Plateau (as on the GBA, by its C).
  L.check(at("FR_INDIGO_PLATEAU_EXTERIOR", 11, 7) and ctx.var("VAR_RECLAMATION_SCENE") == 2,
    "continued in front of the Plateau, LANCE's scene seen: " .. L.where())
  shot("continued")
  L.repel()
  L.step("up")
  L.settle(600)
  L.check(at(CENTER), "back into the Pokemon Center: " .. L.where())
  L.check(spot(LANCE) == "4,7 up" and not L.event(), "LANCE waits there, and does not walk up again: " .. spot(LANCE))
  shot("lance-waiting")
  L.goTo(4, 6)
  L.face("down")
  L.tap("a")
  answer("a", "offer")
  L.untilText("hold on tight", "a", 600)
  shot("hold-on")
  L.through(function() return at("FR_MAHOGANY_TOWN") end, "a", 3000, true)
  L.settle()
  L.check(at("FR_MAHOGANY_TOWN", 11, 8), "the DRAGONITE carries the player to MAHOGANY TOWN, below the shop's door: " .. L.where())
  L.wait(90)
  shot("mahogany")
  L.check(not L.event() and ctx.var("VAR_RECLAMATION_SCENE") == 2, "nothing else happens there yet")
  -- through the shop and the hideout, by its own doors and stairs
  local function go(x, y, map, label)
    L.repel()
    local how = L.goTo(x, y)
    -- on a stair warp the way in is one of its sides
    for _, side in ipairs({ "up", "left", "right", "down" }) do
      if L.session().map ~= map then L.step(side) end
    end
    L.settle(600)
    local ok = L.check(L.session().map == map, label .. ": " .. L.where() .. " (" .. tostring(how) .. ")")
    shot(label:gsub("%W+", "-"))
    return ok
  end
  if not go(11, 7, "FR_MAHOGANY_TOWN_MART", "into the shop") then return L.finish() end
  if not go(7, 1, "FR_TEAM_ROCKET_BASE_B1F", "down the shop's stairs") then return L.finish() end
  L.check(ctx.var("VAR_RECLAMATION_SCENE") == 2, "at the hideout's entrance the Reclamation is still ahead")
  L.finish()
end
