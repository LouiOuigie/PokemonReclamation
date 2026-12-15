-- The two arrangements of the songs the ROM hack took from Crystal: HeartGold's (sound files
-- made by native/gen_music.py) and the ROM's own on the engine's GBA synthesiser. Checked here:
-- which one the engine reports playing on maps of the opening and in battles that start a song
-- by number, the START > BGM row, that the choice is kept in the save, and that FireRed's own
-- songs are left alone. Nobody hears a test: the sound itself is measured by the generator
-- (loop seams, level, notes) and by this driver through the sources the engine really opened.
-- Run: tools/native.py run experience_music
-- phases: play saved
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/native/drivers/lib.lua")(game, "experience_music")
  local phase = os.getenv("TBD_PHASE")
  local Map = require("src.core.game3.map")
  local Audio = require("src.core.game3.audio")
  local ModAudio = require("src.core.game3.mod_audio")
  local CoreMusic = require("src.core.Music")
  local StartMenu = require("src.ui.game3.start_menu")
  local Party = require("src.core.game3.party")
  local Battle = require("src.core.game3.battle")
  local Bridge = require("src.core.game3.battle_bridge")
  local Trainers = require("src.core.game3.scripting.trainers")

  local function playing()
    local current = Audio.currentSong and Audio.currentSong()
    return tonumber(type(current) == "table" and current.id or current), ModAudio.playing()
  end

  if phase == "saved" then
    if not L.boot("continue") then return L.finish() end
    local Music = L.tbd().Music
    L.check(Music.style() == "GBA", "the save remembers the ROM's arrangement (" .. Music.style() .. ")")
    local id, file = playing()
    L.check(id == 347 and file == nil, ("New Bark Town after loading: song %s, sound file %s"):format(tostring(id), tostring(file)))
    return L.finish()
  end

  if not L.boot("new") then return L.finish() end
  local tbd = L.tbd()
  local Music, ctx = tbd.Music, tbd.ctx
  L.check(Music ~= nil, "the music part is loaded")
  if tbd.DayNight then tbd.DayNight.override = 12 end
  local rendered = 0
  for _, song in ipairs(Music.songs) do
    if Music.rendered[song.name] then rendered = rendered + 1 else L.note(song.name .. " is not rendered: it plays the ROM's arrangement") end
  end
  L.check(rendered == #Music.songs, ("%d of %d songs have HeartGold sound files"):format(rendered, #Music.songs))
  L.check(Music.style() == "HG", "a new game starts on HeartGold's arrangement")
  local sess = L.session()
  sess.party = {}
  Party.giveMon(sess, ctx.species("TYPHLOSION"), 60)

  local function go(map, x, y)
    pcall(Map.load, nil, game, map, { x = x, y = y, facing = "down" })
    L.wait(90)
  end
  -- The engine's player of sound files holds the song (it drops one whose file did not decode).
  local function sources(label)
    local current = CoreMusic.current and CoreMusic.current()
    L.check(current ~= nil, label .. ": the engine's file player holds " .. tostring(current))
  end

  -- The maps of the opening through Azalea, by the song each plays in the ROM hack.
  for _, case in ipairs({
    { "FR_NEW_BARK_TOWN", 10, 9, "MUS_NEW_BARK_TOWN" },
    { "FR_NEW_BARK_TOWN_ELMS_LAB", 6, 11, "MUS_ELMS_LAB" },
    { "FR_ROUTE_29", 44, 16, "MUS_ROUTE29" },
    { "FR_CHERRYGROVE_CITY", 30, 12, "MUS_CHERRYGROVE_CITY" },
    { "FR_ROUTE_30", 8, 40, "MUS_ROUTE30" },
    { "FR_VIOLET_CITY", 20, 30, "MUS_VIOLET_CITY" },
    { "FR_VIOLET_CITY_SPROUT_TOWER_1F", 9, 14, "MUS_SPROUT_TOWER" },
    { "FR_ROUTE_32", 12, 40, "MUS_ROUTE30" },
    { "FR_UNION_CAVE_1F", 17, 4, "MUS_UNION_CAVE" },
    { "FR_AZALEA_TOWN", 15, 10, "MUS_AZALEA_TOWN" },
    { "FR_SLOWPOKE_WELL_B1F", 17, 14, "MUS_DARK_CAVE" },
  }) do
    go(case[1], case[2], case[3])
    local id, file = playing()
    L.check(L.session().map == case[1] and id == ctx.C.songs[case[4]] and file == "HG_" .. case[4],
      ("%s plays song %s as %s"):format(case[1], tostring(id), tostring(file)))
  end
  sources("Slowpoke Well")

  -- A Pokemon Center plays FireRed's own song: never replaced.
  go("FR_CHERRYGROVE_CITY_POKEMON_CENTER_1F", 7, 6)
  local id, file = playing()
  L.check(id == ctx.C.songs.MUS_POKE_CENTER and file == nil, ("a Pokemon Center plays FireRed's song %s on the synthesiser (file %s)"):format(tostring(id), tostring(file)))

  -- Battles start their song by number: the ROM hack's rule (GetBattleBGM) picks Crystal's
  -- themes for a Johto Gym Leader, the rival and Team Rocket in Johto.
  go("FR_NEW_BARK_TOWN", 10, 9)
  local function firstWithPic(pic, name)
    local ids = {}
    for _, trainer in pairs(ctx.C.trainers) do ids[#ids + 1] = trainer end
    table.sort(ids)
    for _, trainer in ipairs(ids) do
      local ok, foe = pcall(Trainers.foeFromId, trainer)
      if ok and type(foe) == "table" and tonumber(foe.trainerPic) == pic
          and (not name or Trainers.get(trainer).name == name) then return trainer end
    end
  end
  for _, case in ipairs({ { 151, "MUS_VS_JOHTO_GYM_LEADER", "a Johto Gym Leader" }, { 149, "MUS_VS_JOHTO_RIVAL", "the rival, once he has his name", "SILVER" },
    { 161, "MUS_VS_JOHTO_ROCKET", "a Team Rocket member in Johto" } }) do
    local trainer = firstWithPic(case[1], case[4])
    L.check(Bridge.start(nil, game, Trainers.foeFromId(trainer), { wild = false, trainerId = trainer, noWhiteout = true }), "battle with " .. case[3] .. " started")
    L.toCommand()
    local song, sound = playing()
    L.check(song == ctx.C.songs[case[2]] and sound == "HG_" .. case[2],
      ("%s (trainer %d): song %s as %s"):format(case[3], trainer, tostring(song), tostring(sound)))
    Battle.abort("win")
    L.through(function() return not Battle.isActive() end, "a", 3000, true)
    L.through(function() return true end)
    L.wait(60)
  end
  -- The same Gym Leader class in Kanto keeps FireRed's song.
  go("FR_PALLET_TOWN", 10, 9)
  local brock = ctx.C.trainers.TRAINER_LEADER_BROCK
  Bridge.start(nil, game, Trainers.foeFromId(brock), { wild = false, trainerId = brock, noWhiteout = true })
  L.toCommand()
  id, file = playing()
  L.check(id == ctx.C.songs.MUS_VS_GYM_LEADER and file == nil, ("a Kanto Gym Leader in Kanto: FireRed's song %s (file %s)"):format(tostring(id), tostring(file)))
  Battle.abort("win")
  L.through(function() return not Battle.isActive() end, "a", 3000, true)
  L.through(function() return true end)
  L.wait(60)
  go("FR_NEW_BARK_TOWN", 10, 9)
  id, file = playing()
  L.check(id == 347 and file == "HG_MUS_NEW_BARK_TOWN", "after the battles the town's song is back: " .. tostring(file))

  -- START > BGM.
  L.tap("start")
  L.wait(30)
  local at
  local rows = {}
  for i, entry in ipairs(StartMenu.ENTRIES) do
    rows[i] = tostring(entry.label or entry.id)
    if entry.id == "tbd_music" then at = i end
  end
  L.check(at ~= nil and StartMenu.ENTRIES[at].label == "BGM:DS", "START has the BGM row: " .. table.concat(rows, ", "))
  L.shot("01-start-menu-bgm-ds.png")
  for _ = 1, 12 do
    if StartMenu.cursor == at then break end
    L.tap("down"); L.wait(6)
  end
  L.tap("a")
  L.wait(60)
  id, file = playing()
  L.check(Music.style() == "GBA" and id == 347 and file == nil, ("after choosing it: the ROM's arrangement (song %s, file %s)"):format(tostring(id), tostring(file)))
  L.check(not L.busy(), "the menu closed")
  go("FR_ROUTE_29", 44, 16)
  id, file = playing()
  L.check(id == 348 and file == nil, "Route 29 on the synthesiser")
  L.tap("start")
  L.wait(30)
  L.check(StartMenu.ENTRIES[at].label == "BGM:GBA", "the row now reads BGM:GBA")
  L.shot("02-start-menu-bgm-gba.png")
  L.tap("b")
  L.wait(30)
  -- Back and forth once more by the part's own switch, then leave the ROM's on for the save.
  Music.set("HG"); L.wait(30)
  id, file = playing()
  L.check(file == "HG_MUS_ROUTE29", "switched back to HeartGold's on Route 29: " .. tostring(file))
  Music.set("GBA"); L.wait(30)
  go("FR_NEW_BARK_TOWN", 10, 9)
  L.check(game:saveGame() ~= false, "saved")
  L.wait(30)
  L.finish()
end
