-- Two arrangements of the songs the ROM hack took from Crystal. The ROM's own
-- (Crystal's notes on FireRed's instruments, ADR 0002) come with the ROM and
-- play on the engine's GBA synthesiser. HeartGold's are sound files rendered by
-- native/gen_music.py from the pokeheartgold reference. START > BGM switches
-- between them; the choice is kept in the save; HeartGold's is the default.
-- A song is replaced by its number, so a map, a battle or a script that starts
-- it gets the chosen arrangement. FireRed's own songs are never replaced, and a
-- song whose files have not been rendered plays the ROM's arrangement.
return function(mod, ctx)
  local ModAudio = require("src.core.game3.mod_audio")
  local Audio = require("src.core.game3.audio")
  local songs = require("mods.pokemontbd.data.music")

  local Music = { songs = songs, rendered = {} }
  local keyById = {}
  for _, song in ipairs(songs) do
    local base = "mods/pokemontbd/music/" .. song.name
    if love.filesystem.getInfo(base .. "_intro.wav") then
      local key = "HG_" .. song.name
      mod.content.music:register(key, {
        file = base .. "_intro.wav",
        loopFile = song.loops and (base .. "_loop.wav") or nil,
      })
      keyById[song.id] = key
      Music.rendered[song.name] = true
    end
  end

  -- "HG" (HeartGold's arrangement) or "GBA" (the ROM's own).
  function Music.style()
    return ctx.session() and mod.save:get("music") or "HG"
  end

  -- The engine asks here which sound file stands in for a song. It knows the
  -- cart's songs by name; the ROM hack's added songs have numbers only.
  local songKey = ModAudio.songKey
  ModAudio.songKey = function(id)
    local key = keyById[tonumber(id)]
    if key and Music.style() == "HG" and ModAudio.data and ModAudio.data.audio.songs[key] then return key end
    return songKey(id)
  end

  function Music.set(style)
    assert(style == "HG" or style == "GBA", style)
    mod.save:set("music", style)
    local current = Audio.currentSong and Audio.currentSong()
    local id = type(current) == "table" and current.id or current
    if keyById[tonumber(id)] then Audio.playSong(id, { restart = true }) end -- the same song, the other way
  end

  -- Which song a trainer battle plays: the ROM hack's GetBattleBGM (pokeTBD/src/pokemon.c),
  -- which FireRed's own rule (the engine's) knows nothing of. Every trainer named SILVER
  -- gets Crystal's rival theme (the Champion theme once he is Champion); in Johto a Gym
  -- Leader and a Team Rocket member get Crystal's themes. Everything else is FireRed's.
  local Trainers = require("src.core.game3.scripting.trainers")
  local Catalog = require("src.import.gba.map_catalog")
  local CLASS_LEADER, CLASS_TEAM_ROCKET, CLASS_CHAMPION = 84, 85, 90 -- pokeTBD/include/constants/trainers.h
  local johtoGroup = math.floor(ctx.C.maps.MAP_NEW_BARK_TOWN / 256)
  local function inJohto() -- IsPlayerInJohto (pokeTBD/src/party_menu.c)
    local group = Catalog.groupNumFor(ctx.session().map)
    return group ~= nil and group >= johtoGroup
  end
  local battleRole = Trainers.getBattleMusicRole
  Trainers.getBattleMusicRole = function(trainerId)
    local trainer = Trainers.get(trainerId)
    local class = trainer and tonumber(trainer.class)
    local song
    if trainer and trainer.name == "SILVER" then
      song = class == CLASS_CHAMPION and "MUS_VS_JOHTO_CHAMPION" or "MUS_VS_JOHTO_RIVAL"
    elseif class == CLASS_LEADER and inJohto() then
      song = "MUS_VS_JOHTO_GYM_LEADER"
    elseif class == CLASS_TEAM_ROCKET and inJohto() then
      song = "MUS_VS_JOHTO_ROCKET"
    end
    if song then return "tbd_" .. song, ctx.C.songs[song] end -- no such role in the cart's list: the number is used
    return battleRole(trainerId)
  end

  mod.hooks:wrap("ui.start_menu.items", function(next, g, items)
    items = next(g, items)
    table.insert(items, #items, { -- above EXIT
      id = "tbd_music", label = Music.style() == "HG" and "BGM:DS" or "BGM:GBA",
      onSelect = function()
        Music.set(Music.style() == "HG" and "GBA" or "HG")
        require("src.ui.game3.start_menu").close()
      end,
    })
    return items
  end)

  mod.exports.Music = Music
end
