-- Kanto stays closed until the Reclamation (ADR 0011), and Johto's FLY map: what game does in C.
-- The officers, the guard and the walled doorway are the maps' own scripts.
--   region_map.c   Johto's map in Johto, and everywhere during the Lockout (so FLY reaches no
--                  Kanto town before the Reclamation); its towns' visit flags (sJohtoTownFlags)
--   magnet_train.c the Magnet Train's ride (special DoMagnetTrainScene), from the hack's pictures
--   overworld.c    SetJohtoTownVisited: entering a Johto town, or a building in it, makes it a
--                  FLY destination; the Indigo Plateau too, reached during the Lockout
-- The map itself (layout, picture, player's cell) is the engine's: region 4 of its region map.
return function(mod, ctx)
  local RegionMap = require("src.ui.game3.region_map")
  local Sections = require("src.import.gba.map_sections_extract")

  local TOWNS = { -- map section -> the flag a first visit sets
    MAPSEC_NEW_BARK_TOWN = "FLAG_WORLD_MAP_NEW_BARK_TOWN",
    MAPSEC_CHERRYGROVE_CITY = "FLAG_WORLD_MAP_CHERRYGROVE_CITY",
    MAPSEC_VIOLET_CITY = "FLAG_WORLD_MAP_VIOLET_CITY",
    MAPSEC_AZALEA_TOWN = "FLAG_WORLD_MAP_AZALEA_TOWN",
    MAPSEC_GOLDENROD_CITY = "FLAG_WORLD_MAP_GOLDENROD_CITY",
    MAPSEC_ECRUTEAK_CITY = "FLAG_WORLD_MAP_ECRUTEAK_CITY",
    MAPSEC_OLIVINE_CITY = "FLAG_WORLD_MAP_OLIVINE_CITY",
    MAPSEC_CIANWOOD_CITY = "FLAG_WORLD_MAP_CIANWOOD_CITY",
    MAPSEC_MAHOGANY_TOWN = "FLAG_WORLD_MAP_MAHOGANY_TOWN",
    MAPSEC_BLACKTHORN_CITY = "FLAG_WORLD_MAP_BLACKTHORN_CITY",
    MAPSEC_INDIGO_PLATEAU_JOHTO = "FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO",
    MAPSEC_SILVER_CAVE = "FLAG_WORLD_MAP_MT_SILVER",
  }
  for section, flag in pairs(TOWNS) do
    RegionMap.MAP_LAYER_FLAGS[section] = assert(ctx.C.flags[flag], "unknown flag " .. flag)
  end

  function RegionMap.johtoEverywhere() return ctx.flag("FLAG_LOCKOUT_ACTIVE") end

  local lastMap
  ctx.onFrame(function()
    local game, session = ctx.game(), ctx.session()
    if session.map == lastMap then return end
    lastMap = session.map
    local def = game.data.maps[session.map]
    local section = def and tonumber(def.regionMapSectionId)
    local info = section and Sections.SECTIONS[section]
    if not info then return end
    if TOWNS[info.id] then ctx.setFlag(TOWNS[info.id]) end
    if info.id == "MAPSEC_INDIGO_PLATEAU" and ctx.flag("FLAG_LOCKOUT_ACTIVE") then
      ctx.setFlag("FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO")
    end
  end)

  ---------------------------------------------------------------- the Magnet Train's ride
  -- magnet_train.c: the train comes in from the side it left, keeps pace while the scenery runs
  -- past and the player looks out of its window, then pulls ahead; SAFFRON is to the east. The
  -- layers are the ROM's: scenery, cabin, the player, the train, in the tiles and palettes of
  -- game/graphics/magnet_train (the ROM's own build inputs).
  local Stack = require("src.ui.game3.stack")
  local Audio = require("src.core.game3.audio")
  local Fade = require("src.ui.game3.fade")
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local OwSprites = require("src.core.game3.ow_sprites")

  local TRAIN_WIDTH = 160
  local TRAIN_MIDDLE = (240 - TRAIN_WIDTH) / 2
  local TRAIN_TRAVEL = TRAIN_MIDDLE + TRAIN_WIDTH
  local PLAYER_Y, SCENERY_SPEED = 77, 4
  local TIME_ARRIVED, TIME_LEAVES, TIME_FADE_OUT = 140, 290, 372
  local FADE_FRAMES = 16

  local Ride = { active = false }
  ctx.exports.MagnetTrain = Ride

  local layers, backdrop
  local function read(name)
    local path = os.getenv("TBD_ROOT") .. "/game/graphics/magnet_train/" .. name
    local f = assert(io.open(path, "rb"), "magnet train: no " .. path)
    local data = f:read("*a")
    f:close()
    return data
  end
  local function halfword(data, i) return data:byte(2 * i + 1) + 256 * data:byte(2 * i + 2) end
  local function pictures()
    if layers then return end
    local palettes = {}
    for bank, name in ipairs({ "trees.gbapal", "train.gbapal" }) do
      local data, colours = read(name), {}
      for i = 0, #data / 2 - 1 do
        local v = halfword(data, i)
        colours[i] = { (v % 32) / 31, (math.floor(v / 32) % 32) / 31, (math.floor(v / 1024) % 32) / 31 }
      end
      palettes[bank - 1] = colours
    end
    backdrop = palettes[0][0]
    local tiles = read("tiles.4bpp")
    -- a tilemap of screen size 0 (32x32) or 1 (two of those, side by side)
    local function layer(name)
      local map = read(name)
      local screens = math.max(1, math.floor(#map / 2048))
      local image = love.image.newImageData(256 * screens, 256)
      for cell = 0, #map / 2 - 1 do
        local entry = halfword(map, cell)
        local tile, hflip, vflip = entry % 1024, math.floor(entry / 1024) % 2 == 1, math.floor(entry / 2048) % 2 == 1
        local pal = assert(palettes[math.floor(entry / 4096)], "magnet train: a palette the scene does not load")
        local cx, cy = math.floor(cell / 1024) * 256 + (cell % 32) * 8, math.floor((cell % 1024) / 32) * 8
        for y = 0, 7 do
          for x = 0, 7 do
            local byte = tiles:byte(tile * 32 + y * 4 + math.floor(x / 2) + 1) or 0
            local index = x % 2 == 0 and byte % 16 or math.floor(byte / 16)
            if index ~= 0 then
              local c = pal[index]
              image:setPixel(cx + (hflip and 7 - x or x), cy + (vflip and 7 - y or y), c[1], c[2], c[3], 1)
            end
          end
        end
      end
      local picture = love.graphics.newImage(image)
      picture:setFilter("nearest", "nearest")
      return picture
    end
    layers = { scenery = layer("scenery.bin"), train = layer("train.bin"), cabin = layer("cabin.bin") }
  end

  local function trainX(t)
    local x
    if t < TIME_ARRIVED then -- slows down to the middle
      x = -math.floor(TRAIN_TRAVEL * (TIME_ARRIVED - t) ^ 2 / TIME_ARRIVED ^ 2)
    elseif t < TIME_LEAVES then
      x = 0
    else -- and speeds up out of sight
      x = math.min(math.floor((t - TIME_LEAVES) ^ 2 / 16), TRAIN_TRAVEL)
    end
    return (Ride.eastbound and x or -x) + TRAIN_MIDDLE
  end

  local function wrapped(picture, x)
    local w = picture:getWidth()
    x = x % w
    love.graphics.draw(picture, x - w, 0)
    love.graphics.draw(picture, x, 0)
  end

  function Ride.draw()
    if not Ride.active then return end
    local t = Ride.timer
    local x = trainX(t)
    love.graphics.setColor(backdrop)
    love.graphics.rectangle("fill", 0, 0, 240, 160)
    love.graphics.setColor(1, 1, 1, 1)
    wrapped(layers.scenery, Ride.eastbound and -SCENERY_SPEED * t or SCENERY_SPEED * t)
    wrapped(layers.cabin, x)
    OwSprites.draw(OwSprites.playerGraphicsId(ctx.game()), x + TRAIN_WIDTH / 2 - 8, PLAYER_Y, 0, 0, "down")
    wrapped(layers.train, x)
    -- the scene's own palette fades (a full-screen layer is drawn over the field's)
    local dark = t < FADE_FRAMES and 1 - t / FADE_FRAMES or math.max(0, (t - TIME_FADE_OUT) / FADE_FRAMES)
    if dark > 0 then
      love.graphics.setColor(0, 0, 0, math.min(1, dark))
      love.graphics.rectangle("fill", 0, 0, 240, 160)
      love.graphics.setColor(1, 1, 1, 1)
    end
  end

  local function arrive()
    Ride.active = false
    Stack.pop("magnet_train")
    -- beside the train's door (11,5) in the other station; its map script walks the player off
    local station = Ride.eastbound and "FR_SAFFRON_CITY_MAGNET_TRAIN_STATION" or "FR_GOLDENROD_CITY_MAGNET_TRAIN_STATION"
    Audio.playSe(ctx.C.songs.SE_DING_DONG)
    Map.load(nil, ctx.game(), station, { x = 11, y = 6, facing = "down" })
    Player.setVisible(true)
    Fade.begin(Fade.MODE.FROM_BLACK, 1, function() end)
    Ride.done = true
  end

  ctx.onFrame(function()
    if not Ride.active then return end
    Ride.timer = Ride.timer + 1
    if Ride.timer == TIME_FADE_OUT then Audio.fadeOutBgm(4) end
    -- the C waits for the fade and then for the music to stop: 4 x 16 frames
    if Ride.timer >= TIME_FADE_OUT + 64 then arrive() end
  end)

  ctx.special("DoMagnetTrainScene", function(script)
    pictures()
    Ride.active, Ride.done, Ride.timer = true, false, 0
    Ride.eastbound = ctx.session().map == "FR_GOLDENROD_CITY_MAGNET_TRAIN_STATION"
    script.stateWait = function() return Ride.done end
    Audio.playSong(ctx.C.songs.MUS_MAGNET_TRAIN, { restart = true })
    Stack.push("magnet_train", Ride, { fullscreen = true })
  end)
end
