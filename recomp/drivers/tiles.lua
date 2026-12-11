-- The tileset spot check: Route 35, the first map with a metatile the ROM hack added (0x2D9 at
-- 9,32, a gate post, solid), on a tileset pair built at mod load from the ROM hack's own tileset
-- files (recomp/mod/tilesets.lua, recomp/export_tiles.py). Then New Bark Town on FireRed's own
-- pair and on the built one (the pictures must be the same but for the people), and Will's room,
-- whose secondary tileset is entirely the ROM hack's.
--
-- The pair and the map are registered by a test-only mod, recomp/mod_tiles_demo/, until
-- recomp/mod/main.lua does it itself. run.sh links only the main mod and empties the save folder
-- on a driver's first phase, so link the test mod by hand and run a phase that is not the first:
--
--   ( ROOT="$PWD"; source recomp/env.sh; POKEPORT_IDENTITY=pokemontbd-test-tiles; tbd_fresh_identity
--     mkdir -p "$LOVE_DATA/$POKEPORT_IDENTITY/mods"
--     ln -sfn "$ROOT/recomp/mod_tiles_demo" "$LOVE_DATA/$POKEPORT_IDENTITY/mods/tbd_tiles_demo" )
--   recomp/run.sh tiles demo
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "tiles")
  if not L.boot("new") then return L.finish() end
  local demo = game.mods.exports.tbd_tiles_demo
  if not L.check(demo ~= nil, "the test mod recomp/mod_tiles_demo is loaded (see this driver's header)") then return L.finish() end
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local Zoom = require("src.render.Zoom")
  local NativePack = require("src.import.gba.native_pack")
  local NativeTileset = require("src.core.game3.tileset_native")
  local TilesetAnim = require("src.core.game3.tileset_anim")
  local Coll = require("src.core.CollPermissions")
  local Extract = require("src.import.gba.extract_island1")
  local Tilesets, PAIR = demo.Tilesets, demo.PAIR
  local CUSTOM, CX, CY = 0x2D9, 9, 32
  L.tbd().DayNight.override = 12 -- noon: the pictures must not depend on when the test runs
  L.note(("building the pair at mod load took %.0f ms"):format(Tilesets.pairs[PAIR].seconds * 1000))

  local function where() return ("%s %d,%d"):format(tostring(L.session().map), Player.cellX, Player.cellY) end
  local function go(map, x, y, facing)
    pcall(Map.load, nil, game, map, { x = x, y = y, facing = facing })
    L.wait(90)
    return L.check(L.session().map == map and Player.cellX == x and Player.cellY == y,
      ("placed on %s at %d,%d: %s"):format(map, x, y, where()))
  end
  local function blocked(direction, what)
    local x, y = Player.cellX, Player.cellY
    L.face(direction)
    game.input.state[direction] = true
    L.wait(24)
    game.input.state[direction] = false
    L.wait(20)
    L.check(Player.cellX == x and Player.cellY == y, what .. " is solid: " .. where())
  end
  -- The animations run on one counter that wraps at 640: a picture taken at the same count
  -- shows the same water, sand and flower frames whichever pair is on screen.
  local function shotAtCount(file)
    for _ = 1, 700 do
      if TilesetAnim.counter == 5 then break end
      L.wait(1)
    end
    L.shot(file)
  end

  -- Every cell of a map: the ROM hack's collision bits against what the engine made of them.
  local function collisionAgrees(map)
    local def = game.data.maps[map]
    local blocks, wrong, solid, open, water, ledges = require("mods.pokemontbd.tiles_demo_map")[map].blocks, {}, 0, 0, 0, 0
    for i, word in ipairs(blocks) do
      local x, y = (i - 1) % def.width, math.floor((i - 1) / def.width)
      local bits, coll = math.floor(word / 1024) % 4, def.midLayout:collAt(x, y)
      if Coll.isLedge(coll) then
        ledges = ledges + 1
      elseif Coll.isWater(coll) then
        water = water + 1
        if bits ~= 0 then wrong[#wrong + 1] = ("%d,%d water but solid in the ROM"):format(x, y) end
      elseif bits ~= 0 then
        solid = solid + 1
        if Coll.isWalkable(coll) then wrong[#wrong + 1] = ("%d,%d walkable (0x%02X) but solid in the ROM"):format(x, y, coll) end
      else
        open = open + 1
        if not Coll.isWalkable(coll) then wrong[#wrong + 1] = ("%d,%d solid (0x%02X) but open in the ROM"):format(x, y, coll) end
      end
    end
    L.check(#wrong == 0, ("%s: all %d cells agree with the ROM hack's collision bits (%d solid, %d open, %d water, %d ledges): %s")
      :format(map, #blocks, solid, open, water, ledges, table.concat(wrong, "; ", 1, math.min(#wrong, 8))))
  end

  ---------------------------------------------------------------- the built files against the ROM's
  -- Every metatile FireRed has must come out of the ROM hack's files exactly as the engine's
  -- importer made it from the ROM: all three layers, pixel for pixel, and the palettes.
  local cache = require("src.core.game3.dataset").cache()
  local root = Extract.NATIVE_ROOT or (Extract.CACHE_ROOT .. "/native")
  local compared, different = 0, {}
  for _, file in ipairs({ "mids.idx", "mids_over.idx", "mids_mid.idx" }) do
    local stock = assert(NativePack.decodeIdx(cache:read(root .. "/pallet_outdoor/" .. file)))
    local mine = assert(NativePack.decodeIdx(cache:read(root .. "/" .. PAIR .. "/" .. file)))
    local slot = {}
    for i, mid in ipairs(mine.midIds) do slot[mid] = i - 1 end
    for i, mid in ipairs(stock.midIds) do
      compared = compared + 1
      local at = slot[mid]
      local same = at ~= nil
      for p = 1, same and 256 or 0 do
        if stock.pixels[(i - 1) * 256 + p] ~= mine.pixels[at * 256 + p] then same = false break end
      end
      if not same then different[#different + 1] = ("%s:0x%03X"):format(file, mid) end
    end
  end
  L.check(#different == 0, ("FireRed's own metatiles are identical in the built pair (%d layer pictures compared; different: %s)")
    :format(compared, table.concat(different, " ", 1, math.min(#different, 12))))
  L.check(cache:read(root .. "/pallet_outdoor/palettes.bin") == cache:read(root .. "/" .. PAIR .. "/palettes.bin"),
    "the palettes are identical to the ROM's")

  ---------------------------------------------------------------- Route 35
  local started = love.timer.getTime()
  local atlas = NativeTileset.get(PAIR)
  L.note(("first use of the pair (colouring three atlases, on the main thread) took %.0f ms"):format((love.timer.getTime() - started) * 1000))
  if not L.check(atlas ~= nil and atlas.midToSlot[CUSTOM] ~= nil, "the engine loads the pair's atlas, with metatile 0x2D9 in it") then return L.finish() end

  -- Above the mat of the gate house; the gate post (0x2D9) is down and to the left.
  if not go(demo.ROUTE, CX + 1, CY - 1, "down") then L.shot("stuck.png") return L.finish() end
  local def = game.data.maps[demo.ROUTE]
  local layout = def.midLayout
  L.check(def.pair == PAIR and layout:midAt(CX, CY) == CUSTOM, ("Route 35 is on %s with metatile 0x%03X at %d,%d"):format(tostring(def.pair), layout:midAt(CX, CY), CX, CY))
  L.shot("01-route35-above-gate.png")
  L.walk("down", 1)
  blocked("left", "the gate post (0x2D9), from the mat east of it")
  L.shot("02-route35-east-of-post.png")
  Zoom.offset = -2
  L.wait(40)
  L.shot("03-route35-wide.png")
  Zoom.offset = 0
  L.wait(20)
  blocked("down", "the gate house's roof")
  L.walk("up", 1)
  blocked("left", "the pond (water)")

  if go(demo.ROUTE, CX - 1, CY + 1, "up") then
    L.walk("up", 1)
    blocked("right", "the gate post (0x2D9), from the bank west of it")
    blocked("up", "the pond, from its south bank")
    L.shot("04-route35-west-of-post.png")
    L.walk("left", 2)
    L.walk("down", 1)
  end

  collisionAgrees(demo.ROUTE)

  -- Wild Pokemon: the tall grass in the route's north-east corner is land-encounter ground.
  local grass
  for i = 1, def.width * def.height do
    local x, y = (i - 1) % def.width, math.floor((i - 1) / def.width)
    if Tilesets.pairs[PAIR].behaviors[layout:midAt(x, y)] == 0x02 then grass = { x, y } break end -- MB_TALL_GRASS
  end
  L.check(grass ~= nil and require("src.core.game3.encounters").encounterTypeAt(grass[1], grass[2]) == 1,
    ("tall grass at %s is land-encounter ground on the built pair"):format(grass and (grass[1] .. "," .. grass[2]) or "?"))

  ---------------------------------------------------------------- animation
  -- The pond north of the gate is animated water: its atlas picture must change with the frame.
  if go(demo.ROUTE, CX + 1, CY - 3, "left") then
    local WATER = 0x12B
    local slot = atlas.midToSlot[WATER]
    local function sample()
      local now, out = NativeTileset.get(PAIR), {}
      local ax, ay = (slot % now.cols) * 16, math.floor(slot / now.cols) * 16
      for p = 0, 255 do out[#out + 1] = ("%.3f"):format((now.imageData:getPixel(ax + p % 16, ay + math.floor(p / 16)))) end
      return table.concat(out, ","), TilesetAnim._waterFrame
    end
    local first, firstFrame = sample()
    L.shot("05-route35-pond-a.png")
    L.wait(48)
    local second, secondFrame = sample()
    L.shot("06-route35-pond-b.png")
    L.check(layout:midAt(CX - 1, CY - 3) == WATER and first ~= second and firstFrame ~= secondFrame,
      ("the pond's water animates on the built pair (water frame %d, then %d)"):format(firstFrame, secondFrame))
  end

  ---------------------------------------------------------------- New Bark Town on both pairs
  for _, view in ipairs({ { 0, "" }, { -2, "-wide" } }) do
    Zoom.offset = view[1]
    if go("FR_NEW_BARK_TOWN", 17, 8, "down") then shotAtCount(("07-newbark-stock%s.png"):format(view[2])) end
    if go(demo.TOWN, 17, 8, "down") then shotAtCount(("08-newbark-built%s.png"):format(view[2])) end
  end
  Zoom.offset = 0

  ---------------------------------------------------------------- a tileset that is all the ROM hack's
  -- Will's room: FireRed's Building tileset with the ROM hack's Johto League tileset (its own
  -- tiles, palettes and 309 metatiles). No walking test: the picture and the collision table.
  L.note(("building the pair %s at mod load took %.0f ms"):format(demo.LEAGUE, Tilesets.pairs[demo.LEAGUE].seconds * 1000))
  if go(demo.ROOM, 6, 13, "up") then
    L.shot("09-wills-room.png")
    Zoom.offset = -2
    L.wait(40)
    L.shot("10-wills-room-wide.png")
    Zoom.offset = 0
    collisionAgrees(demo.ROOM)
    L.walk("up", 2)
    L.check(Player.cellX == 6 and Player.cellY == 11, "walked two steps up Will's room: " .. where())
  end
  L.finish()
end
