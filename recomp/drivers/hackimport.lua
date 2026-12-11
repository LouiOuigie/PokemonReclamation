-- Spike: the ROM hack's OWN ROM imported by the symbol-driven importer (no mod, no
-- hand-exported maps). A new game, then straight to New Bark Town: a picture, a sign,
-- a few steps, a person, the song; then maps drawn with tiles the hack made.
-- Run: recomp/hackimport.sh import && recomp/hackimport.sh
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "hackimport")
  local U = require("tests.drivers.util")
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local Message = require("src.ui.game3.message")
  local Audio = require("src.core.game3.audio")
  local MapCatalog = require("src.import.gba.map_catalog")

  for _ = 1, 900 do if game.phase == "boot" and game.boot then break end U.wait(1) end
  game:_handleBootAction({ action = "new_game", name = "LOUIE", gender = 0 })
  for _ = 1, 4000 do if game.phase == "field" then break end U.wait(1) end
  L.wait(60)
  if not L.check(game.phase == "field" and game.session ~= nil, "a new game reached the field: " .. tostring(game.session and game.session.map)) then
    L.shot("stuck-boot.png")
    return L.finish()
  end
  L.through(function() return true end, "a", 600)

  -- Which maps does this data have that vanilla FireRed does not?
  local vanilla = {}
  for _, group in pairs(require("src.import.gba.map_groups_firered").groups) do
    for _, name in ipairs(group.maps) do vanilla[name] = true end
  end
  local total, new, missing = 0, {}, {}
  for _ in pairs(game.data.maps) do total = total + 1 end
  local groups = require("src.import.gba.tbd_symbols").groups()
  for gi = 0, #groups.group_order - 1 do
    for _, name in ipairs(groups.groups[gi].maps) do
      if not vanilla[name] then
        local id = MapCatalog.pretToEngine(name)
        if game.data.maps[id] then new[#new + 1] = id else missing[#missing + 1] = id end
      end
    end
  end
  L.note(("maps loaded: %d; in the hack only: %d loaded, %d not loaded"):format(total, #new, #missing))
  L.note("hack-only map ids: " .. table.concat(new, " "))
  if #missing > 0 then L.note("hack-only maps NOT loaded: " .. table.concat(missing, " ")) end
  L.check(game.data.maps.FR_NEW_BARK_TOWN ~= nil, "New Bark Town is a map of the imported data")

  local function song()
    local now = Audio.currentSong()
    return tostring(now and now.id)
  end
  local function go(map, x, y, facing, picture)
    local ok, err = pcall(Map.load, nil, game, map, { x = x, y = y, facing = facing })
    if not ok then L.note("Map.load " .. map .. ": " .. tostring(err)) end
    L.wait(120)
    L.through(function() return true end, "a", 600)
    local def = game.data.maps[map]
    L.check(game.session.map == map and Player.cellX == x and Player.cellY == y,
      ("at %s %d,%d (%sx%s), song id %s"):format(tostring(game.session.map), Player.cellX, Player.cellY,
        tostring(def and def.width), tostring(def and def.height), song()))
    L.shot(picture)
  end
  -- Press A at what is in front; the first page as the player sees it, then all pages.
  local function read(label, picture)
    L.lines()
    L.tap("a")
    L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 300, true)
    if picture then L.shot(picture) end
    L.through(function() return true end)
    local lines = L.lines()
    for i, line in ipairs(lines) do lines[i] = line:gsub("\n", " / ") end
    L.check(#lines > 0, label .. ": " .. table.concat(lines, " | "))
  end

  -- New Bark Town, below the town sign (10,10).
  go("FR_NEW_BARK_TOWN", 10, 11, "up", "01-new-bark-town.png")
  L.check(song() == "347", "New Bark Town plays MUS_NEW_BARK_TOWN (347), a song only the hack has: " .. song())
  read("the town sign", "02-town-sign.png")
  L.walk("down", 2)
  L.walk("right", 2)
  L.shot("03-after-walking.png")
  -- 13,13 is the wall of the house below Gold's: one more step must be refused.
  game.input.state.right = true
  L.wait(24)
  game.input.state.right = false
  L.wait(20)
  L.check(Player.cellX == 12 and Player.cellY == 13, "the house wall at 13,13 is solid")

  -- The fisher starts at 17,9 and wanders: reload until he is still there.
  local Objects = require("src.core.game3.objects")
  for _ = 1, 6 do
    go("FR_NEW_BARK_TOWN", 17, 10, "up", "04-fisher.png")
    if Objects.at(17, 9) then break end
  end
  read("the fisher at 17,9", "05-fisher-text.png")

  -- A door (the warp at 14,7 into Gold's house) and a map edge (west onto Route 29).
  go("FR_NEW_BARK_TOWN", 14, 8, "up", "06-golds-door.png")
  for _ = 1, 200 do
    if game.session.map ~= "FR_NEW_BARK_TOWN" then break end
    game.input.state.up = true
    L.wait(1)
  end
  game.input.state.up = false
  L.through(function() return true end, "a", 600)
  L.wait(60)
  L.check(game.session.map == "FR_NEW_BARK_TOWN_GOLDS_HOUSE_1F",
    ("through the door at 14,7: %s %d,%d, song id %s"):format(tostring(game.session.map), Player.cellX, Player.cellY, song()))
  L.shot("07-golds-house.png")
  go("FR_NEW_BARK_TOWN", 2, 8, "left", "08-west-edge.png")
  L.walk("left", 4)
  L.wait(30)
  L.check(game.session.map == "FR_ROUTE_29",
    ("walked west off New Bark Town: %s %d,%d, song id %s"):format(tostring(game.session.map), Player.cellX, Player.cellY, song()))
  L.shot("09-route-29.png")

  -- Tiles the hack made.
  go("FR_ROUTE_35", 3, 8, "up", "10-route-35.png")
  read("Route 35's sign at 3,7", nil)
  go("FR_GOLDENROD_CITY_MAGNET_TRAIN_STATION", 9, 15, "up", "11-magnet-train-station.png")
  -- Will's room: the hack's map script walks the challenger in from the door.
  pcall(Map.load, nil, game, "FR_JOHTO_LEAGUE_WILLS_ROOM", { x = 6, y = 14, facing = "up" })
  L.wait(200)
  L.through(function() return true end, "a", 900)
  L.note(("Will's room: entered at 6,14, now at %d,%d, song id %s"):format(Player.cellX, Player.cellY, song()))
  L.shot("12-johto-league-will.png")

  -- A trainer the hack added (Camper Elliot, TRAINER id above FireRed's 742) at 10,20, facing down.
  local Party = require("src.core.game3.party")
  local ok = Party.giveMon(game.session, 6, 50) -- a CHARIZARD to fight with
  L.check(ok, "a CHARIZARD joined the party")
  go("FR_ROUTE_35", 10, 24, "up", "10b-route-35-trainers.png")
  L.lines()
  L.walk("up", 1) -- into his sight (3 tiles): he walks up and challenges
  if L.check(L.toCommand(3000), "a battle with a trainer of the hack reached the command menu") then
    local st = L.battle()
    local said = L.lines()
    for i, line in ipairs(said) do said[i] = line:gsub("\n", " / ") end
    L.note("before the menu: " .. table.concat(said, " | "))
    L.check(L.foeName() == "SANDSHREW" and st.enemy.mon.level == 21,
      ("his first is the hack's sParty_CamperElliot lead, SANDSHREW level 21: %s level %s"):format(L.foeName(), tostring(st.enemy.mon.level)))
    L.shot("10c-trainer-battle.png")
  end
  L.finish()
end
