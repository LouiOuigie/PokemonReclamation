-- scene: summons
-- Oak's Summons (pokeTBD/data/maps/PalletTown/scripts.inc, OakSummonsScene, and
-- PalletTown_ProfessorOaksLab/scripts.inc, EnterForSummons / TrySummons).
-- start: scenario summons (the game continued after the rematch's credits: the
-- player outside their house, VAR_MAP_SCENE_PALLET_TOWN_OAK = 4).
--   play    1. with 79 species owned: OAK walks up, asks for more and leaves; the player
--              walks to the lab by its door, OAK only rates the POKeDEX; with the 80th
--              species he gives the Summons when spoken to.
--           2. a new game, 80 owned: OAK walks up, leads the player into the lab (the
--              script's own warp), the Summons at his desk; the reminder when spoken
--              to again; out by the door, Pallet Town free to walk; SAVE.
--   resume  CONTINUE: the Summons is remembered, OAK waits at Vermilion harbour.
-- Not covered: the rematch's credits that set the scene (the League's driver), the
-- walk or flight to Vermilion (FireRed's own Kanto), OAK's POKeDEX rating itself.
-- Run: tools/native.py run scene_summons     Look: tools/native.py sheet .tbd/native/scene_summons
-- phases: play resume
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_summons-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Audio = require("src.core.game3.audio")
  local Dex = require("src.core.game3.dex")
  local Map = require("src.core.game3.map")
  local Message = require("src.ui.game3.message")
  local tbd, ctx

  local shots = 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%s%02d-%s.png"):format(phase == "play" and "1" or "2", shots, name))
  end
  local function sess() return L.session() end
  local function song()
    local current = Audio.currentSong()
    return tonumber(type(current) == "table" and current.id or current) or 0
  end
  local function where() return ("%s %d,%d %s"):format(tostring(sess().map), Player.cellX, Player.cellY, tostring(Player.facing)) end
  local function at(map, x, y, facing)
    return sess().map == map and Player.cellX == x and Player.cellY == y and (not facing or Player.facing == facing)
  end
  local function oak(id) return Objects.find(id) end
  local function oakAt(id, x, y)
    local eo = oak(id)
    return eo ~= nil and eo.visible and not eo.hidden and eo.cellX == x and eo.cellY == y
  end
  local saidInOrder = L.saidInOrder
  local function scene(tag, stop, beats, midway) return L.playScene(shot, tag, stop, beats, midway) end
  local function songAt(songs, needle)
    for _, row in ipairs(songs) do if row[1]:find(needle, 1, true) then return row[2] end end
  end
  local function quiet() return not L.busy() end

  local PALLET, LAB = "FR_PALLET_TOWN", "FR_OAKS_LAB"
  local OAK_TOWN, OAK_LAB = 3, 4 -- LOCALID_PALLET_PROF_OAK, LOCALID_OAKS_LAB_PROF_OAK

  if phase == "resume" then
    if not L.continueThroughTitle() then return L.finish() end
    tbd = L.tbd(); ctx = tbd.ctx
    if tbd.DayNight then tbd.DayNight.override = 12 end
    L.wait(30)
    shot("continued")
    L.check(sess().map == PALLET, "CONTINUE: in Pallet Town (" .. where() .. ")")
    L.check(ctx.flag("FLAG_RECEIVED_JOHTO_SUMMONS"), "the Summons is remembered")
    L.check(not ctx.flag("FLAG_HIDE_VERMILION_CITY_PROF_OAK"), "OAK is shown at Vermilion harbour")
    L.check(ctx.var("VAR_MAP_SCENE_PALLET_TOWN_OAK") == 3 and ctx.var("VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB") == 9,
      "the scene does not replay: town 3, lab 9")
    L.check(not oakAt(OAK_TOWN, 6, 9) and quiet(), "nobody walks up; the player is free")
    -- Vermilion harbour itself (reached by FLY or on foot in play; here looked at only).
    Map.load(nil, game, "FR_VERMILION_CITY", { x = 24, y = 30, facing = "right" })
    L.wait(90)
    L.check(oakAt(9, 25, 30), "OAK stands on the dock at Vermilion (25,30)")
    shot("vermilion-oak-waits")
    return L.finish()
  end

  if not L.boot("new") then return L.finish() end
  tbd = L.tbd(); ctx = tbd.ctx
  if tbd.DayNight then tbd.DayNight.override = 12 end
  local S = ctx.C.songs

  ------------------------------------------------------------------ 1. with 79 species
  tbd.scenario("summons")
  sess().dex.caught = {}
  sess().dex.owned = sess().dex.caught
  for i = 1, 79 do Dex.setCaught(sess().dex, i) end
  L.check(at(PALLET, 6, 8), "the Summons start: outside the player's house (" .. where() .. ")")
  local arrived
  local lines = scene("few", quiet, {
    { "oak-appears", function() return oakAt(OAK_TOWN, 14, 14) or (oak(OAK_TOWN) and oak(OAK_TOWN).visible and oak(OAK_TOWN).moving) end },
    { "oak-arrived", function() arrived = arrived or oakAt(OAK_TOWN, 6, 9); return arrived end },
    { "oak-leaving", function() return arrived and oak(OAK_TOWN).cellY >= 12 end },
  })
  saidInOrder(lines, { "OAK: Ah, LOUIE!", "How much have you filled in your", "May I see it?", "Let's see…",
    "You've caught 79…", "A fine start, CHAMPION", "When you have caught 80 kinds", "I will have something to ask" }, "79 owned: OAK asks for more")
  L.check(not L.said(lines, "Follow me"), "79 owned: he does not lead the player away")
  L.check(ctx.var("VAR_MAP_SCENE_PALLET_TOWN_OAK") == 3 and not ctx.flag("FLAG_RECEIVED_JOHTO_SUMMONS"), "79 owned: the town's scene is over, no Summons yet")
  L.check(at(PALLET, 6, 8) and not (oak(OAK_TOWN) and oak(OAK_TOWN).visible and not oak(OAK_TOWN).hidden), "OAK has walked off; the player is free (" .. where() .. ")")
  shot("few-oak-gone")

  -- To the lab on foot, by its door.
  L.walk("down", 1); L.walk("right", 5); L.walk("down", 5); L.walk("right", 5)
  L.check(at(PALLET, 16, 14), "below the lab's door (" .. where() .. ")")
  L.walk("up", 1)
  L.through(function() return sess().map == LAB and quiet() end, "a", 900)
  L.wait(40)
  L.check(sess().map == LAB and oakAt(OAK_LAB, 6, 3), "in the lab, OAK at his desk (" .. where() .. ")")
  L.walk("up", Player.cellY - 4)
  L.face("up")
  L.tap("a")
  lines = scene("few-rating", quiet)
  L.check(not L.said(lines, "West of here lies JOHTO") and not ctx.flag("FLAG_RECEIVED_JOHTO_SUMMONS"), "79 owned: in the lab he only rates the POKeDEX")
  L.note("his rating began: " .. (tostring(lines[1]):gsub("\n", " / ")))
  Dex.setCaught(sess().dex, 80)
  L.face("up")
  L.tap("a")
  lines = scene("few-summons", quiet)
  saidInOrder(lines, { "OAK: LOUIE! Champion twice over", "There is nothing left in KANTO", "West of here lies JOHTO", "of mine, PROF. ELM.",
    "A ship to JOHTO leaves from", "Bring your very best team. I will meet you at the dock." }, "80 owned: spoken to in the lab, OAK gives the Summons")
  L.check(ctx.flag("FLAG_RECEIVED_JOHTO_SUMMONS") and not ctx.flag("FLAG_HIDE_VERMILION_CITY_PROF_OAK"), "the Summons is given: OAK will be at Vermilion")

  ------------------------------------------------------------------ 2. with 80 species
  tbd.freshGame()
  for _ = 1, 4000 do if game.phase == "field" and L.session() and #L.session().party == 0 and not L.busy() then break end L.wait(1) end
  L.wait(60)
  tbd.scenario("summons")
  local townSong = song()
  L.check(not ctx.flag("FLAG_RECEIVED_JOHTO_SUMMONS") and ctx.flag("FLAG_HIDE_VERMILION_CITY_PROF_OAK"), "a new game: no Summons, no OAK at Vermilion")
  local songs, followed, labSong
  lines, songs = scene("town", function() return sess().map == LAB end, {
    { "oak-appears", function() return oak(OAK_TOWN) and oak(OAK_TOWN).visible and oak(OAK_TOWN).cellX <= 13 end },
    { "oak-halfway", function() return oak(OAK_TOWN) and oak(OAK_TOWN).visible and oak(OAK_TOWN).cellY <= 11 end },
    { "following", function() followed = followed or song() == S.MUS_FOLLOW_ME; return followed and Player.cellX >= 9 end },
    { "at-the-door", function() return song() == S.MUS_FOLLOW_ME and Player.cellX == 16 and Player.cellY == 14 and not Player.moving end },
    { "oak-in-door", function() return song() == S.MUS_FOLLOW_ME and oak(OAK_TOWN) and oak(OAK_TOWN).cellY == 13 end },
  }, true)
  saidInOrder(lines, { "You're back, are you?", "How much have you filled in your", "May I see it?", "Let's see…",
    "You've caught… 80!? Now, this is impressive!", "There's something I wanted to ask of you, LOUIE.", "Come. Follow me." }, "80 owned: OAK asks the player to follow")
  L.check(songAt(songs, "Ah, LOUIE") == townSong and townSong == S.MUS_PALLET, ("Pallet's own song while he talks (%s)"):format(tostring(songAt(songs, "Ah, LOUIE"))))
  L.check(followed, "MUS_FOLLOW_ME played on the way into the lab")
  lines, songs = scene("lab", quiet, {
    { "oak-walks-in", function()
      local walking = sess().map == LAB and oak(OAK_LAB) and oak(OAK_LAB).visible and oak(OAK_LAB).cellY <= 9 and oak(OAK_LAB).cellY >= 7
      if walking then labSong = song() end
      return walking
    end },
    { "entering", function() return sess().map == LAB and Player.cellY <= 11 end },
    { "oak-at-desk", function() return oakAt(OAK_LAB, 6, 3) and Player.cellY <= 6 end },
  })
  saidInOrder(lines, { "OAK: LOUIE! Champion twice over, and a POKéDEX this full…", "There is nothing left in KANTO that can test you.",
    "West of here lies JOHTO. New POKéMON, eight GYMS, and a friend", "of mine, PROF. ELM.", "A ship to JOHTO leaves from VERMILION HARBOR.",
    "Bring your very best team. I will meet you at the dock." }, "the Summons at OAK's desk")
  -- overworld.c: a warp to a map with another song starts that map's song, so the
  -- lab's plays from the door on and the script's fadedefaultbgm changes nothing.
  L.check(labSong == S.MUS_OAK_LAB, "the lab's own song from the door on (song " .. tostring(labSong) .. ")")
  L.check(at(LAB, 6, 4, "up") and oakAt(OAK_LAB, 6, 3), "the player stands before OAK at his desk (" .. where() .. ")")
  L.check(songAt(songs, "Champion twice over") == S.MUS_OAK_LAB and song() == S.MUS_OAK_LAB,
    ("fadedefaultbgm: the lab's own song under the Summons (%s)"):format(tostring(songAt(songs, "Champion twice over"))))
  L.check(ctx.flag("FLAG_RECEIVED_JOHTO_SUMMONS") and not ctx.flag("FLAG_HIDE_VERMILION_CITY_PROF_OAK"), "FLAG_RECEIVED_JOHTO_SUMMONS set, OAK shown at Vermilion")
  L.check(ctx.var("VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB") == 9 and ctx.var("VAR_MAP_SCENE_PALLET_TOWN_OAK") == 3
    and ctx.flag("FLAG_HIDE_OAK_IN_PALLET_TOWN"), "scene variables: lab 9, town 3, OAK hidden in the town")
  shot("lab-after")

  -- Spoken to again: the reminder, then his rating.
  L.tap("a")
  lines = scene("reminder", quiet)
  saidInOrder(lines, { "OAK: The ship to JOHTO is waiting", "Bring your very best team." }, "spoken to again: the reminder")

  -- Out by the door: the town does not replay the scene.
  L.walk("down", 12 - Player.cellY)
  for _ = 1, 600 do -- the mat: down once more leaves
    if sess().map == PALLET then break end
    game.input.state.down = true
    L.wait(1)
  end
  game.input.state.down = false
  L.through(function() return sess().map == PALLET and quiet() end, "a", 900)
  L.wait(60)
  L.check(at(PALLET, 16, 14) and song() == S.MUS_PALLET, "out of the lab by its door, Pallet's song (" .. where() .. ", song " .. song() .. ")")
  L.check(not (oak(OAK_TOWN) and oak(OAK_TOWN).visible and not oak(OAK_TOWN).hidden), "no OAK in the town")
  L.walk("left", 3)
  L.check(quiet(), "free to walk: the way to Vermilion is the player's")
  shot("town-free")
  L.check(#sess().party == 6 and sess().money == 50000, "nothing else changed: six Pokemon, 50000")
  L.check(game:saveGame() ~= false, "saved")
  L.wait(30)
  L.finish()
end
