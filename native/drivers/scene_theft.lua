-- scene: theft
-- The Theft in the ship's cabin and the start of the Lockout
-- (game/data/maps/TheftShip_Cabin/scripts.inc, src/theft.c TheftTakeEverything,
-- then NewBarkTown_ElmsLab's WakeUp up to the end of ELM's first speech).
-- start: progression from the Send-off: scenario sendoff, OAK's battle won
-- (shortened: his Pokemon at 1 HP), the script's own warp into the cabin.
--   play    the cabin scene line by line, the fade, waking in ELM's lab; the
--           Lockout's state; SAVE.
--   resume  CONTINUE on the title screen: the same state, the scene does not replay.
-- Variants (tools/native.py run scene_theft --variant NAME):
--   changed  the party was changed before the Send-off: LAPRAS leads, SNORLAX is
--            nicknamed BIGGUY, JOLTEON holds LEFTOVERS, DRAGONITE was put in the PC,
--            and the bag also has a TM and berries.
--   film     as play, at real speed from the cabin on, with a clip (frames-theft)
--            for tools/native.py film.
-- Every page is checked against the screen: a picture, the song playing, no
-- fade under way and the room visible above the text box.
-- Not covered: the lab after ELM's first speech (scene_elms_lab), Max's battles
-- with the Stolen Party and the Reclamation (their own scenes).
-- Run: tools/native.py run scene_theft     Look: tools/native.py sheet .tbd/native/scene_theft
-- phases: play resume
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")
local variant = os.getenv("TBD_VARIANT") or ""
local record = variant == "film" and dofile(root .. "/native/drivers/rec.lua")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_theft-" .. phase .. (variant ~= "" and "-" .. variant or ""))
  if record then record(game, L) end
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Audio = require("src.core.game3.audio")
  local ModAudio = require("src.core.game3.mod_audio")
  local Battle = require("src.core.game3.battle")
  local Pokemon = require("src.core.game3.pokemon")
  local Storage = require("src.core.game3.storage")
  local Bag = require("src.core.game3.bag")
  local Fade = require("src.ui.game3.fade")
  local Message = require("src.ui.game3.message")
  local tbd, ctx, S, C

  local dir = os.getenv("POKEPORT_SHOT_DIR")
  local shots, lastShot = 0, nil
  local function shot(name)
    shots = shots + 1
    lastShot = ("%s%02d-%s.png"):format(phase == "play" and "1" or "2", shots, name)
    L.shot(lastShot)
  end
  -- How much of the picture above the text box is not black (0 to 1).
  local function lit(file)
    local f = io.open(dir .. "/" .. file, "rb")
    if not f then return -1 end
    local data = love.image.newImageData(love.filesystem.newFileData(f:read("*a"), file))
    f:close()
    local w, h, bright, total = data:getWidth(), math.floor(data:getHeight() * 0.6), 0, 0
    for y = 0, h - 1, 4 do
      for x = 0, w - 1, 4 do
        local r, g, b = data:getPixel(x, y)
        total = total + 1
        if r + g + b > 0.3 then bright = bright + 1 end
      end
    end
    return bright / total
  end
  local function sess() return L.session() end
  local function song()
    local current = Audio.currentSong()
    return tonumber(type(current) == "table" and current.id or current) or 0
  end
  local function where() return ("%s %d,%d %s"):format(tostring(sess().map), Player.cellX, Player.cellY, tostring(Player.facing)) end
  local function quiet() return not L.busy() end
  local function monName(mon) return ((mon.nickname and mon.nickname ~= "") and mon.nickname or Pokemon.name(mon.species)) .. " " .. mon.level end
  local function names(list)
    local out = {}
    for i, mon in ipairs(list) do out[i] = monName(mon) end
    return table.concat(out, ", ")
  end
  local function pocket(name)
    local out = {}
    for _, slot in ipairs(Bag.listPocket(sess().bag, name)) do out[#out + 1] = slot.id .. "x" .. slot.qty end
    table.sort(out)
    return table.concat(out, " ")
  end
  local function stored()
    local out = {}
    local storage = Storage.ensure(sess())
    for b = 1, Storage.TOTAL_BOXES_COUNT do
      for s = 1, Storage.IN_BOX_COUNT do
        local mon = storage.boxes[b].mons[s]
        if mon then out[#out + 1] = mon end
      end
    end
    return out
  end
  local function shown(id, x, y, facing)
    local eo = Objects.find(id)
    return eo ~= nil and eo.visible and not eo.hidden and eo.cellX == x and eo.cellY == y and (not facing or eo.facing == facing)
  end
  local function someone(id)
    local eo = Objects.find(id)
    return eo ~= nil and eo.visible and not eo.hidden
  end

  local VERMILION, CABIN, LAB = "FR_VERMILION_CITY", "FR_THEFT_SHIP_CABIN", "FR_NEW_BARK_TOWN_ELMS_LAB"
  local MAX, GRUNT1, GRUNT2 = 1, 2, 3 -- LOCALID_THEFT_SHIP_*
  local changed = variant == "changed"
  local PARTY = changed and "LAPRAS 71, BLAZE 74, BIGGUY 69, JOLTEON 68, NIDOKING 68" or "BLAZE 75, LAPRAS 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66"
  local SEALED = changed and "DRAGONITE 66, PIDGEY 5, RATTATA 5, ZUBAT 5" or "PIDGEY 5, RATTATA 5, ZUBAT 5"

  -- The Lockout's state, as the Theft leaves it. `keys`: the key items pocket before.
  local function lockout(label, keys)
    local stolen = ctx.state().stolen
    L.check(#sess().party == 0, label .. ": the party is empty")
    L.check(sess().money == 3000, label .. ": 3000 left (" .. tostring(sess().money) .. ")")
    L.check(pocket("ITEMS") == "" and pocket("POKE_BALLS") == "" and pocket("BERRY_POUCH") == "" and pocket("TM_CASE") == "",
      label .. ": items, balls, berries and TMs are gone")
    L.check(pocket("KEY_ITEMS") == keys and Bag.has(sess().bag, C.items.ITEM_BICYCLE, 1), label .. ": key items kept (" .. pocket("KEY_ITEMS") .. ")")
    L.check(#stored() == 0, label .. ": the PC shows no Pokemon (" .. #stored() .. ")")
    L.check(ctx.flag("FLAG_LOCKOUT_ACTIVE") and not ctx.flag("FLAG_SYS_POKEMON_GET"), label .. ": FLAG_LOCKOUT_ACTIVE set, FLAG_SYS_POKEMON_GET clear")
    if not L.check(stolen ~= nil, label .. ": the stolen goods are recorded") then return end
    L.check(names(stolen.party) == PARTY, label .. ": the Stolen Party in order: " .. names(stolen.party))
    L.check(names(stolen.sealed) == SEALED and stolen.sealedBoxCount == 1, label .. ": sealed from the PC, compacted: " .. names(stolen.sealed))
    L.check(stolen.money == 54500, label .. ": 54500 taken (50000 + OAK's 7500 - 3000): " .. tostring(stolen.money))
    local function took(pocketName, id, qty)
      for _, slot in ipairs(stolen.bag[pocketName] or {}) do if slot.id == id and slot.qty == qty then return true end end
    end
    L.check(took("ITEMS", C.items.ITEM_POTION, 5) and took("POKE_BALLS", C.items.ITEM_ULTRA_BALL, 10), label .. ": 5 POTIONS and 10 ULTRA BALLS taken")
    if changed then
      L.check(took("TM_CASE", C.items.ITEM_TM26, 1) and took("BERRY_POUCH", C.items.ITEM_ORAN_BERRY, 3), label .. ": TM26 and 3 ORAN BERRIES taken")
      local jolteon, bigguy = stolen.party[4], stolen.party[3]
      L.check((jolteon.heldItem or jolteon.item) == C.items.ITEM_LEFTOVERS, label .. ": JOLTEON still holds LEFTOVERS")
      L.check(bigguy.nickname == "BIGGUY" and bigguy.species == C.species.SPECIES_SNORLAX, label .. ": SNORLAX keeps its nickname")
      local forMax = tbd.Theft.partyForMax(ctx.state(), false)
      L.check(forMax[1].species == C.species.SPECIES_LAPRAS and #forMax == 5, "Max would lead with LAPRAS, five Pokemon")
    else
      L.check(stolen.party[1].nickname == "BLAZE" and stolen.party[1].species == C.species.SPECIES_CHARIZARD, label .. ": CHARIZARD keeps its nickname")
    end
  end

  if phase == "resume" then
    if not L.continueThroughTitle() then return L.finish() end
    tbd = L.tbd(); ctx = tbd.ctx; C = ctx.C; S = C.songs
    L.wait(60)
    shot("continued")
    L.check(sess().map == LAB and Player.cellX == 6 and Player.cellY == 4, "CONTINUE: in ELM's lab (" .. where() .. ")")
    L.check(quiet() and ctx.var("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB") == 1, "the waking scene does not replay")
    lockout("after CONTINUE", ctx.state().sceneTheftKeys)
    L.check(ctx.flag("FLAG_HIDE_THEFT_SHIP_ROCKETS") and ctx.flag("FLAG_HIDE_VERMILION_CITY_PROF_OAK"), "the Rockets and OAK stay hidden")
    L.check(sess().healMap == LAB or tostring(sess().healMap):find("NEW_BARK"), "a white-out leads to New Bark Town (" .. tostring(sess().healMap) .. ")")
    L.check(song() == S.MUS_ELMS_LAB, "the lab's song (" .. song() .. ")")
    L.walk("down", 1)
    L.check(quiet() and Player.cellY == 5, "the player can walk")
    return L.finish()
  end

  ------------------------------------------------------------------ the Send-off, shortened
  if not L.boot("new") then return L.finish() end
  tbd = L.tbd(); ctx = tbd.ctx; C = ctx.C; S = C.songs
  if tbd.DayNight then tbd.DayNight.override = 12 end
  tbd.scenario("sendoff")
  L.wait(90)
  if changed then
    -- What a player may do between the Summons and the dock (done on the save
    -- itself, not through the menus: those are the basics' and the PC's tests).
    local party = sess().party
    party[1], party[2] = party[2], party[1]
    party[3].nickname = "BIGGUY"
    party[4].item, party[4].heldItem = C.items.ITEM_LEFTOVERS, C.items.ITEM_LEFTOVERS
    L.check(Storage.deposit(sess(), 6), "DRAGONITE put in the PC (the current box)")
    Bag.add(sess().bag, C.items.ITEM_TM26, 1)
    Bag.add(sess().bag, C.items.ITEM_ORAN_BERRY, 3)
    L.note("changed party: " .. names(party) .. "; PC: " .. names(stored()))
  end
  local keys = pocket("KEY_ITEMS")
  L.face("right")
  L.tap("a")
  L.through(function() return Battle.isActive() end, "a", 3000, true)
  L.check(L.toCommand(), "OAK's battle began")
  local turns = 0
  repeat
    L.foeToOneHp()
    L.healPlayer()
    turns = turns + 1
    L.useMove(changed and 1 or 4) -- SURF, or AERIAL ACE
  until not L.toCommand() or turns > 80
  L.check(not Battle.isActive() and sess().money == 57500, "OAK beaten in " .. turns .. " turns, 57500 in hand")
  L.lines()

  ------------------------------------------------------------------ aboard
  L.through(function() return sess().map == CABIN end, "a", 3000, true)
  if record then L.clip("theft") end
  -- Each page: the picture, the song, whether a fade is under way, how much of the room shows.
  local facts = {}
  local function scene(tag, stop, beats, midway)
    local from = shots
    local lines, pages = L.playScene(function(name)
      if record and name:find("-page%d+$") then L.wait(110) end -- time to read the page in the film
      shot(name)
      if name:find("-page%d+$") then
        facts[#facts + 1] = { file = lastShot, fade = Fade.isActive(), lit = lit(lastShot), sound = ModAudio.playing(), map = sess().map }
      end
    end, tag, stop, beats, midway)
    local n = 0
    for i = #facts, 1, -1 do
      if facts[i].page then break end
      n = n + 1
    end
    for i = #facts - n + 1, #facts do facts[i].page, facts[i].song = pages[i - (#facts - n)][1], pages[i - (#facts - n)][2] end
    return lines, pages, from
  end
  local function fact(needle)
    for _, row in ipairs(facts) do if row.page and row.page:find(needle, 1, true) then return row end end
  end
  -- A page as the player must see it: no fade, the room above the box, the right song.
  local function visible(needle, wantSong, songName)
    local row = fact(needle)
    if not L.check(row ~= nil, "page shown: " .. needle) then return end
    L.check(not row.fade and row.lit > 0.03, ("'%s' is on a visible screen (fade %s, %.0f%% of the picture lit, %s)"):format(needle, tostring(row.fade), row.lit * 100, row.file))
    L.check(row.song == wantSong, ("'%s' under %s (song %s)"):format(needle, songName, tostring(row.song)))
  end

  local se = {}
  local playSe = Audio.playSe
  Audio.playSe = function(id, ...)
    se[#se + 1] = tonumber(id)
    return playSe(id, ...)
  end
  local function heard(id) for _, played in ipairs(se) do if played == id then return true end end end

  local fadeFrames, fadeText, blackFrames, takenAtText = 0, false, 0, nil
  local cabinFrames, blackSong, blackFading = 0, nil, nil
  local function watch() -- every frame
    local taken = ctx.state().stolen ~= nil
    if taken and takenAtText == nil then takenAtText = Message.isOpen() end
    if taken and sess().map == CABIN then
      if Fade.isActive() then
        fadeFrames = fadeFrames + 1
        fadeText = fadeText or Message.isOpen()
      elseif fadeFrames > 0 then
        blackFrames = blackFrames + 1
        if blackFrames == 45 then blackSong, blackFading = song(), Audio._fadeOut ~= nil end
      end
    end
    return sess().map == LAB
  end
  local lines = scene("cabin", watch, {
    { "arriving", function() return sess().map == CABIN end },
    { "arrived", function() return sess().map == CABIN and not Fade.isActive() end },
    { "arrived-later", function() cabinFrames = cabinFrames + 1; return cabinFrames >= 20 end },
    { "max-at-the-door", function() return shown(MAX, 2, 2) end },
    { "max-before-the-player", function() return shown(MAX, 2, 3) and not Objects.find(MAX).moving end },
    { "grunt1-in", function() return shown(GRUNT1, 1, 3) and not Objects.find(GRUNT1).moving end },
    { "grunt2-in", function() return shown(GRUNT2, 3, 3) and not Objects.find(GRUNT2).moving end },
    { "taken", function() return ctx.state().stolen ~= nil end }, -- TheftTakeEverything has run
    { "fade-begins", function() return fadeFrames >= 4 end },
    { "fade-halfway", function() return fadeFrames >= 8 end },
    { "fade-late", function() return fadeFrames >= 13 end },
    { "black", function() return blackFrames >= 20 end },
    { "black-late", function() return blackFrames >= 50 end },
  }, true)
  local black = lit(lastShot)
  L.saidInOrder(lines, {
    "The ship left VERMILION HARBOR and sailed west through the night.",
    "LOUIE was resting in the cabin when the engines went quiet…",
    "So this is the CHAMPION of KANTO.",
    "I am MAX, an EXECUTIVE of TEAM ROCKET.",
    "This ship is ours now. And so, I think, is everything you carry.",
    "Don't reach for those POKé BALLS. There are far more of us aboard",
    "than there are of you.",
    "We already have your Trainer ID. Your PC BOXES are locked. Every",
    "POKéMON you ever caught is ours.",
    "Take it. All of it.",
    "The GRUNTS took LOUIE's POKéMON, items and money!",
    "MAX: A CHAMPION with no POKéMON is just a kid on a boat.",
    "Put this one over the side. We are close enough to shore.",
  }, "the cabin scene's words")
  visible("The ship left VERMILION HARBOR", S.MUS_SS_ANNE, "the ship's song")
  visible("when the engines went quiet", S.MUS_SS_ANNE, "the ship's song")
  for _, needle in ipairs({ "So this is the CHAMPION", "I am MAX", "This ship is ours now", "Don't reach for those", "than there are of you",
    "We already have your Trainer ID", "ever caught is ours", "Take it. All of it.", "The GRUNTS took", "A CHAMPION with no", "Put this one over the side" }) do
    visible(needle, S.MUS_ENCOUNTER_ROCKET, "MUS_ENCOUNTER_ROCKET")
  end
  L.check(heard(S.SE_DOOR) and heard(S.SE_M_TAKE_DOWN), "the door is heard before Max, and SE_M_TAKE_DOWN at the taking")
  L.check(takenAtText == false, "TheftTakeEverything runs between Max's order and the next line (no text box open)")
  L.check(fadeFrames >= 13 and fadeText == false, "the fade to black starts after the last text box closed (" .. fadeFrames .. " frames seen)")
  -- sound.c: the fade to the map's own song takes 16 x 8 frames, longer than the
  -- script's delay 60, so the Rocket theme is still fading out when the warp comes.
  L.check(blackSong == S.MUS_ENCOUNTER_ROCKET and blackFading == true, "fadedefaultbgm: Rocket's theme is fading out in the dark (song " .. tostring(blackSong) .. ")")
  L.check(blackFrames >= 50, "the screen stays black for the script's delay 60 before the warp")
  for _, row in ipairs(facts) do
    L.check(not row.fade, "no page was shown during a fade: " .. tostring(row.page))
  end

  ------------------------------------------------------------------ ELM's lab
  lockout("in the dark, before the lab", keys)
  local labSong
  local labLines = scene("lab", quiet, {
    { "lab-fading-in", function() return sess().map == LAB and Fade.isActive() end },
    { "lab-arrived", function()
      local there = sess().map == LAB and not Fade.isActive()
      if there then labSong = song() end
      return there
    end },
  })
  if record then L.clipEnd() end
  Audio.playSe = playSe
  L.saidInOrder(labLines, {
    "………… ……………………",
    "LOUIE came to on a cot in an unfamiliar laboratory.",
    "ELM: Oh! You're awake! Easy, now.",
    "A fisherman found you washed up on the shore east of town.",
    "I am PROF. ELM. This is NEW BARK TOWN, in the JOHTO region.",
    "PROF. OAK called ahead to say his CHAMPION was on the way.",
    "…TEAM ROCKET took the ship? And every one of your POKéMON?",
    "I thought they had recently disbanded…", -- issue 90: "three years ago" was reworded in the game
    "Rest a moment. Then come and talk to me. A TRAINER should not be",
    "without a POKéMON.",
  }, "waking in ELM's lab: the words")
  for _, needle in ipairs({ "………… ……………………", "came to on a cot", "ELM: Oh! You're awake!", "A fisherman found you", "without a POKéMON." }) do
    visible(needle, S.MUS_ELMS_LAB, "the lab's song")
  end
  L.check(labSong == S.MUS_ELMS_LAB, "the lab's song from the first frame the lab shows (" .. tostring(labSong) .. ")")
  L.note("the lab's song is played as " .. tostring(ModAudio.playing() or "the ROM's own arrangement"))
  L.check(sess().map == LAB and Player.cellX == 6 and Player.cellY == 4 and Player.facing == "up", "the player came to at 6,4 facing ELM (" .. where() .. ")")
  L.check(shown(1, 6, 3), "ELM stands before the player (6,3)")
  L.check(not someone(5) and not someone(6), "GOLD and the officer are not in the lab yet")
  L.check(ctx.var("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB") == 1, "the lab's scene is 1: awake and choosing")
  L.check(ctx.flag("FLAG_HIDE_THEFT_SHIP_ROCKETS") and ctx.flag("FLAG_HIDE_VERMILION_CITY_PROF_OAK"), "the Rockets and OAK are hidden again")
  L.check(tostring(sess().healMap):find("NEW_BARK") ~= nil, "setrespawn: a white-out leads to New Bark Town (" .. tostring(sess().healMap) .. ")")
  lockout("in ELM's lab", keys)
  L.check(quiet(), "ELM's first speech is over and the player is free")
  shot("lab-free")
  L.note(("the dark screen before the lab: %.1f%% of the picture lit"):format(black * 100))
  L.check(black < 0.005, "the screen was black before the warp")
  ctx.state().sceneTheftKeys = keys -- for the resume phase only
  L.check(game:saveGame() ~= false, "saved")
  L.wait(30)
  L.finish()
end
