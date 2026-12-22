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
-- FLY and the Town Map: during the Lockout, on Route 26 and on the Plateau, Johto's map only,
-- with a real FLY by button presses (START, POKeMON, PIDGEOT, FLY, a town); a Johto town's
-- first visit making it a destination; KANTO's gate's walled doorway; with Kanto open, Kanto's
-- map in Kanto and Johto's in Johto.
-- Does not cover: walking Route 27 and Tohjo Falls end to end (their exits are checked as data).
-- Run: tools/native.py run scene_kanto_blockers    pictures: tools/native.py sheet .tbd/native/scene_kanto_blockers
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_kanto_blockers")
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local RegionMap = require("src.ui.game3.region_map")
  local StartMenu = require("src.ui.game3.start_menu")
  local PartyMenu = require("src.ui.game3.party_menu")
  local Map = require("src.core.game3.map")
  local Collision = require("src.core.game3.collision")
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
    -- since 2026-12-21 the gates are joined: the officers and Kanto's walled doorway (below) close them
    { "FR_VICTORY_ROAD_GATE", "FR_ROUTE_22_NORTH_ENTRANCE FR_ROUTE_26 FR_ROUTE_28 FR_VICTORY_ROAD_JOHTO" },
  }) do
    L.check(exits(row[1]) == row[2], row[1] .. " leads only to: " .. exits(row[1]))
  end

  ---------------------------------------------------------------- Kanto open (after the Reclamation)
  L.restartScenario("magnettrain")
  L.check(ctx.var("VAR_KANTO_OPEN") == 1 and ctx.flag("FLAG_HIDE_KANTO_BLOCKERS") and not ctx.flag("FLAG_LOCKOUT_ACTIVE"),
    "the Magnet Train start: the Reclamation won, Kanto open")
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

  ---------------------------------------------------------------- with Kanto open: the maps
  local function flyMap()
    RegionMap.show({ mode = "fly", session = L.session() })
    for _ = 1, 300 do if RegionMap.inputReady() then break end L.wait(1) end
    L.wait(20)
    local names, region = {}, RegionMap.state().selectedRegion
    for _, t in ipairs(RegionMap.flyTargets()) do names[t.sec] = t end
    return region, names
  end
  Map.load(nil, game, "FR_PALLET_TOWN", { x = 6, y = 8, facing = "down" })
  L.wait(60)
  local region, targets = flyMap()
  L.shot("32-fly-kanto-open.png")
  L.check(region == 0 and targets.MAPSEC_PALLET_TOWN and not targets.MAPSEC_NEW_BARK_TOWN, "Kanto open: in Kanto, FLY shows Kanto's map and its towns")
  RegionMap.close(true) -- true: no party menu to go back to
  L.wait(30)
  Map.load(nil, game, "FR_GOLDENROD_CITY", { x = 15, y = 31, facing = "down" })
  L.wait(60)
  region, targets = flyMap()
  L.shot("33-fly-johto-open.png")
  L.check(region == 4 and targets.MAPSEC_GOLDENROD_CITY and not targets.MAPSEC_PALLET_TOWN, "in Johto, FLY shows Johto's map")
  RegionMap.close(true) -- true: no party menu to go back to
  L.wait(30)

  ---------------------------------------------------------------- the Lockout: FLY by button presses
  L.restartScenario("victoryroad")
  L.check(at("FR_ROUTE_26", 7, 7), "on Route 26 again")
  -- START > POKéMON > PIDGEOT > FLY
  local function openFly()
    L.tap("start")
    for _ = 1, 60 do if StartMenu.isOpen() then break end L.wait(1) end
    local row
    for i, entry in ipairs(StartMenu.ENTRIES or {}) do if entry.id == "pokemon" then row = i end end
    for _ = 1, 12 do
      if StartMenu.cursor == row then break end
      L.tap(StartMenu.cursor < row and "down" or "up")
      L.wait(4)
    end
    L.tap("a")
    for _ = 1, 200 do if PartyMenu.isOpen() then break end L.wait(1) end
    L.wait(40)
    for _ = 1, 8 do
      if PartyMenu.cursor == 2 then break end
      L.tap(PartyMenu.cursor == 1 and "right" or "up")
      L.wait(6)
    end
    L.tap("a")
    L.wait(20)
    local fly
    for i, action in ipairs(PartyMenu.ACTIONS or {}) do
      if tostring(type(action) == "table" and (action.label or action.id) or action):upper():find("FLY", 1, true) then fly = i end
    end
    if not L.check(fly ~= nil, "PIDGEOT's menu has FLY") then return false end
    for _ = 1, 10 do
      if PartyMenu.actionCursor == fly then break end
      L.tap("down")
      L.wait(6)
    end
    L.tap("a")
    for _ = 1, 300 do if RegionMap.isOpen() and RegionMap.inputReady() then break end L.wait(1) end
    L.wait(30)
    return L.check(RegionMap.isOpen(), "FLY opens the map")
  end
  local function cursorTo(x, y)
    for _ = 1, 60 do
      if RegionMap.cursorX == x and RegionMap.cursorY == y then return true end
      for _ = 1, 30 do if RegionMap.inputReady() then break end L.wait(1) end
      local key = RegionMap.cursorX < x and "right" or RegionMap.cursorX > x and "left" or RegionMap.cursorY < y and "down" or "up"
      game.input.state[key] = true
      L.wait(2)
      game.input.state[key] = false
      L.wait(8)
    end
  end
  if openFly() then
    local names = {}
    for _, t in ipairs(RegionMap.flyTargets()) do names[t.sec] = t end
    local kanto = {}
    for sec in pairs(names) do if sec:find("PALLET") or sec:find("VIRIDIAN") or sec:find("SAFFRON") or sec:find("ISLAND") then kanto[#kanto + 1] = sec end end
    L.check(RegionMap.state().selectedRegion == 4 and #kanto == 0 and names.MAPSEC_NEW_BARK_TOWN,
      "during the Lockout the FLY map is Johto's: no Kanto town among the destinations (" .. table.concat(kanto, " ") .. ")")
    L.check(RegionMap.hasSwitchButton() == false, ("no switching to another map; the player's cell on Route 26 is %d,%d"):format(RegionMap.cursorX, RegionMap.cursorY))
    L.shot("40-fly-lockout.png")
    local town = names.MAPSEC_NEW_BARK_TOWN
    cursorTo(town.x, town.y)
    L.shot("41-fly-new-bark.png")
    L.tap("a")
    for _ = 1, 1500 do if at("FR_NEW_BARK_TOWN") and not L.busy() then break end L.wait(1) end
    L.settle()
    L.check(at("FR_NEW_BARK_TOWN"), "FLY takes the player to New Bark Town: " .. L.where())
    L.wait(20)
    L.shot("42-fly-in.png")
    L.wait(150)
    L.shot("42b-flown-new-bark.png")
  end

  ---------------------------------------------------------------- visits make destinations; the Plateau
  ctx.setFlag("FLAG_WORLD_MAP_AZALEA_TOWN", false)
  Map.load(nil, game, "FR_AZALEA_TOWN", { x = 18, y = 19, facing = "down" }) -- a jump: only the arrival matters
  L.wait(60)
  L.check(ctx.flag("FLAG_WORLD_MAP_AZALEA_TOWN"), "arriving in a Johto town makes it a FLY destination")
  L.restartScenario("league")
  ctx.setFlag("FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO", false)
  L.goTo(11, 16)
  L.step("down")
  L.settle()
  L.check(L.session().map == "FR_INDIGO_PLATEAU_EXTERIOR" and ctx.flag("FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO"),
    "reaching the Plateau during the Lockout makes it a destination on Johto's map")
  local region2, targets2 = flyMap()
  local plateau = targets2.MAPSEC_INDIGO_PLATEAU_JOHTO
  L.check(plateau and RegionMap.cursorX == plateau.x and RegionMap.cursorY == plateau.y,
    ("on the Plateau (a Kanto map) the player stands at Johto's Plateau cell (%d,%d)"):format(RegionMap.cursorX, RegionMap.cursorY))
  L.shot("43-fly-from-plateau.png")
  L.check(region2 == 4 and targets2.MAPSEC_INDIGO_PLATEAU_JOHTO and not targets2.MAPSEC_PALLET_TOWN and not targets2.MAPSEC_VIRIDIAN_CITY,
    "from the Plateau, too, only Johto's map (region " .. tostring(region2) .. ")")
  RegionMap.close(true) -- true: no party menu to go back to
  L.wait(30)
  RegionMap.show({ mode = "normal", session = L.session() }) -- the TOWN MAP
  for _ = 1, 400 do if RegionMap.inputReady() then break end L.wait(1) end
  L.wait(20)
  L.shot("44-town-map.png")
  L.check(RegionMap.state().selectedRegion == 4 and not RegionMap.hasSwitchButton() and not RegionMap.hasMapPreview(),
    "the Town Map is Johto's too, with no switch button")
  RegionMap.close(true) -- true: no party menu to go back to
  L.wait(30)

  ---------------------------------------------------------------- Kanto's gate: the doorway walled
  local function westDoor()
    Map.load(nil, game, "FR_ROUTE_22_NORTH_ENTRANCE", { x = 3, y = 6, facing = "left" })
    L.wait(60)
    L.settle()
    for _ = 1, 4 do
      if L.session().map ~= "FR_ROUTE_22_NORTH_ENTRANCE" then break end
      L.step("left")
      L.settle(200)
    end
    return L.session().map
  end
  L.check(westDoor() == "FR_ROUTE_22_NORTH_ENTRANCE", "during the Lockout KANTO's gate has no way west into JOHTO's gate: " .. L.where())
  L.shot("45-kanto-gate-walled.png")
  L.restartScenario("magnettrain")
  L.check(westDoor() == "FR_VICTORY_ROAD_GATE", "with Kanto open the west doorway leads into JOHTO's gate: " .. L.where())
  L.shot("46-kanto-gate-open.png")
  L.finish()
end
