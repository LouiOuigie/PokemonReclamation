-- scene: kanto-blockers (Kanto stays closed until the Reclamation, ADR 0011)
-- Starts: scenario victoryroad (Route 26, below the League's reception gate), scenario league
-- (the Plateau's Pokemon Center) and scenario magnettrain (Kanto open), each a new game in
-- this one run.
-- Covers: the gate's badge check on walking in (passed; refused without the RISINGBADGE and
-- put back on Route 26), its officer afterwards, the east officer at both trigger cells and
-- spoken to, the east door leading nowhere; from the Plateau down the steps to Route 23: the
-- guard in front of Kanto's cave door, the door shut behind him, Johto's own cave mouth drawn
-- and open; that Routes 26 and 27 and Tohjo Falls lead only to each other, New Bark Town and
-- the gate; with Kanto open (after the Reclamation): no east officer, no guard.
-- FLY and the Town Map during the Lockout: see the `fly` section below.
-- Does not cover: walking Route 27 and Tohjo Falls end to end (their exits are checked as data).
-- Run: tools/native.py run scene_kanto_blockers    pictures: tools/native.py sheet .tbd/native/scene_kanto_blockers
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_kanto_blockers")
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local MapCatalog = require("src.import.gba.map_catalog")
  local OFFICER, EAST_OFFICER = 1, 2
  if not L.startScenario("victoryroad") then return L.finish() end
  local ctx = L.tbd().ctx
  local function at(map, x, y) return L.session().map == map and (not x or (Player.cellX == x and Player.cellY == y)) end
  local function talkTo(x, y, direction, needle)
    L.goTo(x, y)
    L.face(direction)
    L.lines()
    L.tap("a")
    L.untilText(needle, "a", 600)
  end
  local function done() return L.through(function() return not L.busy() end, "a") end

  ---------------------------------------------------------------- the gate: the badge check
  L.check(at("FR_ROUTE_26", 7, 7) and ctx.flag("FLAG_LOCKOUT_ACTIVE") and ctx.var("VAR_KANTO_OPEN") == 0,
    "on Route 26 below the gate, during the Lockout, Kanto closed")
  L.shot("01-route26.png")
  L.lines()
  L.step("up")
  L.settle(120)
  L.check(L.session().map == "FR_VICTORY_ROAD_GATE", "the door on Route 26 leads into the gate: " .. L.where())
  L.untilText("Only trainers who have collected", "a", 900)
  L.shot("02-badge-check.png")
  L.untilText("go right on through", "a")
  L.shot("03-go-through.png")
  done()
  L.saidInOrder(L.lines(), { "Only trainers who have collected all eight JOHTO GYM BADGES may pass.", "Oh! The eight BADGES of JOHTO!",
    "Please, go right on through! VICTORY ROAD is straight ahead." }, "the officer's badge check on walking in")
  L.check(ctx.var("VAR_MAP_SCENE_VICTORY_ROAD_GATE") == 1 and L.session().map == "FR_VICTORY_ROAD_GATE", "checked once: VAR_MAP_SCENE_VICTORY_ROAD_GATE is 1")
  local officer = Objects.find(OFFICER)
  talkTo(officer.cellX + 1, officer.cellY, "left", "go right on through")
  L.shot("04-officer-again.png")
  done()
  local lines = L.lines()
  L.check(L.said(lines, "Oh! The eight BADGES of JOHTO!") and not L.said(lines, "Only trainers"), "spoken to, the officer waves the player through")

  ---------------------------------------------------------------- the gate: the east officer
  local east = Objects.find(EAST_OFFICER)
  L.check(east and east.visible ~= false and east.cellX == 14 and east.cellY == 6, "an officer stands at the east door (14,6)")
  for _, y in ipairs({ 5, 7 }) do
    L.goTo(13, y)
    L.lines()
    L.step("right")
    L.check(L.event(), ("stepping east to 14,%d: the officer stops the player"):format(y))
    L.untilText("VIRIDIAN CITY", "a", 600)
    L.shot(("%02d-east-stop-%d.png"):format(y == 5 and 5 or 7, y))
    L.untilText("until further", "a")
    if y == 5 then L.shot("06-east-closed.png") end
    done()
    L.saidInOrder(L.lines(), { "This way lies ROUTE 22 and VIRIDIAN CITY.", "Sorry. The road east is closed to LEAGUE challengers until further", "notice." },
      "the east officer's refusal at 14," .. y)
    L.check(at("FR_VICTORY_ROAD_GATE", 13, y), "the player is walked back west to 13," .. y .. ": " .. L.where())
  end
  talkTo(13, 6, "right", "VIRIDIAN CITY")
  L.shot("08-east-officer-talk.png")
  done()
  L.check(L.said(L.lines(), "The road east is closed"), "spoken to, he says the same")
  L.check(ctx.var("VAR_KANTO_OPEN") == 0 and not ctx.flag("FLAG_HIDE_KANTO_BLOCKERS"), "nothing opened Kanto")

  ---------------------------------------------------------------- the gate without the eighth badge
  L.restartScenario("victoryroad")
  ctx.setFlag("FLAG_JOHTO_BADGE08_GET", false) -- "a player who got here some other way" (the script's comment)
  L.lines()
  L.step("up")
  L.untilText("You don't have all eight yet", "a", 1200)
  L.shot("10-not-enough.png")
  done()
  L.settle()
  L.saidInOrder(L.lines(), { "Only trainers who have collected all eight JOHTO GYM BADGES may pass.", "You don't have all eight yet. Come back when you do." },
    "without the RISINGBADGE the officer refuses")
  L.check(at("FR_ROUTE_26", 7, 7) and ctx.var("VAR_MAP_SCENE_VICTORY_ROAD_GATE") == 0, "and the player is put back on Route 26 at 7,7: " .. L.where())
  L.shot("11-back-on-route26.png")

  ---------------------------------------------------------------- the Plateau: Route 23's guard
  L.restartScenario("league")
  L.check(at("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 4, 4), "the League start: in the Plateau's Pokemon Center")
  L.goTo(11, 16)
  L.step("down")
  L.settle()
  L.check(L.session().map == "FR_INDIGO_PLATEAU_EXTERIOR", "the Center's door leads out to the Plateau: " .. L.where())
  L.shot("20-plateau.png")
  for _ = 1, 30 do
    if L.session().map ~= "FR_INDIGO_PLATEAU_EXTERIOR" then break end
    if not L.step("down") then break end
  end
  L.settle()
  L.check(L.session().map == "FR_ROUTE_23", "down the steps is Route 23: " .. L.where())
  local guard
  for _, eo in pairs(Objects._byId) do if eo.cellX == 18 and eo.cellY == 29 then guard = eo end end
  L.check(guard and guard.visible ~= false and not guard.hidden, "a guard stands in front of Kanto's cave door (18,29)")
  talkTo(18, 30, "up", "VIRIDIAN CITY")
  L.shot("21-cave-guard.png")
  L.untilText("until further notice", "a")
  L.shot("22-cave-guard-closed.png")
  L.untilText("beside the PLATEAU's steps", "a")
  L.shot("23-cave-guard-hint.png")
  done()
  L.saidInOrder(L.lines(), { "This cave runs down to ROUTE 22 and VIRIDIAN CITY.", "It's closed to LEAGUE challengers until further notice. Sorry.",
    "The cave you came up through is the one beside the PLATEAU's steps." }, "the guard's words")
  L.check(L.goTo(18, 28, true) == nil and L.session().map == "FR_ROUTE_23", "there is no way past him to Kanto's cave door (18,28): " .. L.where())
  -- Johto's own mouth, right of the steps: drawn during the Lockout and open
  L.goTo(15, 1)
  L.shot("24-johto-mouth.png")
  L.step("up")
  L.settle()
  L.check(at("FR_VICTORY_ROAD_JOHTO", 14, 7), "the door right of the steps (15,0) leads into Johto's Victory Road, one step in from its mouth: " .. L.where())
  L.shot("25-victory-road-johto.png")
  L.step("up")
  L.settle()
  L.check(at("FR_ROUTE_23", 15, 1), "and back out to Route 23, one step out of the door: " .. L.where())

  ---------------------------------------------------------------- the roads to the gate lead nowhere else
  local function exits(map)
    local def, out = game.data.maps[map], {}
    for _, c in ipairs(def.connections or {}) do out[#out + 1] = tostring(c.map or c.mapId or c.target) end
    for _, w in ipairs(def.warps or def.warpEvents or {}) do out[#out + 1] = tostring(w.destMap or w.map or w.dest) end
    table.sort(out)
    local unique = {}
    for _, name in ipairs(out) do if unique[#unique] ~= name then unique[#unique + 1] = name end end
    return table.concat(unique, " ")
  end
  for _, row in ipairs({
    { "FR_ROUTE_27", "FR_NEW_BARK_TOWN FR_ROUTE_26 FR_ROUTE_27_SANDSTORM_HOUSE FR_TOHJO_FALLS" },
    { "FR_TOHJO_FALLS", "FR_ROUTE_27" },
    { "FR_ROUTE_26", "FR_ROUTE_26_DAY_OF_WEEK_SIBLINGS_HOUSE FR_ROUTE_26_HEAL_HOUSE FR_ROUTE_27 FR_VICTORY_ROAD_GATE" },
    { "FR_VICTORY_ROAD_GATE", "FR_ROUTE_26 FR_VICTORY_ROAD_JOHTO" },
  }) do
    L.check(exits(row[1]) == row[2], row[1] .. " leads only to: " .. exits(row[1]))
  end

  ---------------------------------------------------------------- Kanto open (after the Reclamation)
  L.restartScenario("magnettrain")
  L.check(ctx.var("VAR_KANTO_OPEN") == 1 and ctx.flag("FLAG_HIDE_KANTO_BLOCKERS") and not ctx.flag("FLAG_LOCKOUT_ACTIVE"),
    "the Magnet Train start: the Reclamation won, Kanto open")
  local Map = require("src.core.game3.map")
  Map.load(nil, game, "FR_VICTORY_ROAD_GATE", { x = 13, y = 6, facing = "right" }) -- no road is walked here: a jump for the test
  L.wait(60)
  done() -- the badge check: this start never walked through the gate
  L.check(Objects.find(EAST_OFFICER) == nil or Objects.find(EAST_OFFICER).visible == false or Objects.find(EAST_OFFICER).hidden,
    "the east officer is gone")
  L.goTo(14, 5)
  L.goTo(14, 7)
  L.settle()
  L.check(not L.event() and at("FR_VICTORY_ROAD_GATE", 14, 7), "nobody stops the player at the east door: " .. L.where())
  L.shot("30-gate-open.png")
  Map.load(nil, game, "FR_ROUTE_23", { x = 18, y = 31, facing = "up" })
  L.wait(60)
  L.goTo(18, 29)
  L.shot("31-route23-open.png")
  L.step("up")
  L.settle()
  L.check(L.session().map == "FR_VICTORY_ROAD_2F", "no guard: Kanto's cave door leads into Kanto's Victory Road: " .. L.where())

  L.finish()
end
