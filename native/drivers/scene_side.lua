-- scene: side (the side scene in Celadon)
-- Starts: scenario magnettrain (the Reclamation won), placed at the head of the stairs on the
-- room's floor (the way across Kanto is not this scene's), and on by playing.
-- Covers: everyone and everything in the room that answers to A, the question (NO, then YES), the
-- battle lost (the driver gives the lead SPLASH for it) and then won, what is said afterwards, the KANTO POKeDEX's diploma, and the room's
-- lines at the earlier points of the story (those states are set by the driver).
-- Placed by the driver, not played: the room's floor, the earlier story states, the full POKeDEX.
-- Run: tools/native.py run scene_side    pictures: tools/native.py sheet .tbd/native/scene_side
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_side")
  local Player = require("src.core.game3.player")
  local Map = require("src.core.game3.map")
  local Battle = require("src.core.game3.battle")
  local Transition = require("src.core.game3.battle_transition")
  local Choice = require("src.ui.game3.choice")
  local Pokemon = require("src.core.game3.pokemon")
  local Dex = require("src.core.game3.dex")
  local Diploma = require("src.ui.game3.diploma")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  if not L.startScenario("magnettrain") then return L.finish() end
  local ctx = L.tbd().ctx
  local shots = 0
  local function shot(name) shots = shots + 1; L.shot(("%02d-%s.png"):format(shots, name)) end
  local ROOM = "FR_CELADON_CITY_CONDOMINIUMS_3F"
  local TRAINER = ctx.C.trainers.TRAINER_SCIENTIST_LOUIE
  local function done() return L.through(function() return not L.busy() end, "a") end
  local function beaten() return Flags.isTrainerDefeated(Space.store, TRAINER) end
  local function talk(x, y, direction)
    L.goTo(x, y)
    L.face(direction)
    L.lines()
    L.tap("a")
    L.wait(20)
  end
  -- talk, keep a picture of the first page, read to the end
  local function hear(x, y, direction, tag, lines)
    talk(x, y, direction)
    shot(tag)
    done()
    local heard = L.lines()
    L.saidInOrder(heard, lines, tag)
    return heard
  end

  -- placed at the head of the front stairs
  Map.load(nil, game, ROOM, { x = 11, y = 3, facing = "down" })
  L.wait(60)
  if not L.check(L.session().map == ROOM, "on the room's floor: " .. L.where()) then return L.finish() end
  shot("room")

  local MAKER = { 3, 9, "up" }
  local INTRO = { "I made this game!" }
  local ASK = { "You beat your old team with", "Think you can beat the guy" }
  local DEXLINE = { "When you finish your KANTO" }

  -- everyone and everything else
  hear(0, 11, "up", "person-a", { "MAX: Whoa! Did I scare you?", "I was one of the programmers",
    "Look how much closer you've grown" })
  hear(4, 11, "up", "person-b", { "DORI: Hi! I'm LOUIE's sister.", "I said no." })
  hear(1, 13, "left", "person-c", { "ANDREW: I playtested this game!", "Well, I owe you an apology." })
  hear(1, 10, "up", "thing-1", { "It's the game program! Messing with" })
  hear(5, 10, "up", "thing-2", { "Someone's playing a game instead of" })
  hear(1, 13, "up", "thing-3", { "It's the script!" })
  hear(8, 13, "up", "sign", { "COPLAN FREAKS" })

  -- the question, declined
  L.check(not beaten(), "the challenge is open")
  talk(MAKER[1], MAKER[2], MAKER[3])
  L.untilText(ASK[1], "a", 600)
  shot("maker-ask")
  L.through(function() return Choice.isOpen() end, "a", 1500, true)
  L.wait(10)
  L.check(Choice.isOpen(), "a question with two answers")
  shot("maker-yesno")
  L.tap("b")
  done()
  local heard = L.lines()
  L.saidInOrder(heard, INTRO, "greeting")
  L.saidInOrder(heard, ASK, "the question")
  L.saidInOrder(heard, DEXLINE, "declined: on to the POKéDEX")
  shot("declined")
  L.check(not beaten() and not Battle.isActive(), "declining leaves the challenge open")

  local function challenge(tag)
    talk(MAKER[1], MAKER[2], MAKER[3])
    L.untilText(ASK[1], "a", 600)
    L.through(function() return Choice.isOpen() end, "a", 1500, true)
    L.wait(10)
    L.tap("a")
    L.through(function() return Transition.isActive() or Battle.isActive() end, "a", 4000, true)
    local st, pic = L.trainerOpening()
    if not L.check(st ~= nil, tag .. ": the battle opens") then return false end
    shot(tag .. "-battle-opens")
    local team = {}
    for i, mon in ipairs(st.foeParty) do team[i] = Pokemon.name(mon.species) .. " " .. mon.level end
    L.check(pic == 164, tag .. ": picture 164 (" .. tostring(pic) .. ")")
    L.check(table.concat(team, ", ") == "MAGNETON 65, WEEZING 65, PORYGON2 66, STARMIE 66, METAGROSS 67, URSARING 68",
      tag .. ": the team is " .. table.concat(team, ", "))
    return true
  end

  -- lost: the white-out, and the challenge is still there
  -- so that the battle can be lost: SPLASH in the first slot, for this battle only
  local lead = L.session().party[1]
  local move, pp = lead.moves[1], lead.pp[1]
  lead.moves[1], lead.pp[1] = ctx.C.moves.MOVE_SPLASH, 40
  if not challenge("lost") then return L.finish() end
  L.loseBattle(function() shot("lost-command") end)
  lead.moves[1], lead.pp[1] = move, pp
  -- the white-out, then the nurse's words to the end
  local Rush = require("src.ui.game3.whiteout_rush")
  for _ = 1, 1200 do if Rush.isActive() and Rush.phase() == "wait" then break end L.wait(1) end
  for _ = 1, 60 do if not Rush.isActive() then break end L.tap("a") L.wait(10) end
  L.untilText("We hope you excel!", "a", 9000)
  done()
  L.settle(600)
  L.check(L.session().map ~= ROOM and not beaten(), "losing whites out and leaves the challenge open: " .. L.where())
  shot("lost-home")
  L.note("battle said: " .. table.concat(L.lines(), " | "))

  Map.load(nil, game, ROOM, { x = 11, y = 3, facing = "down" })
  L.wait(60)
  if not challenge("won") then return L.finish() end
  L.winBattle(function() shot("won-command") end)
  L.untilText("I knew all the moves.", "a", 3000)
  shot("won-after")
  done()
  heard = L.lines()
  L.saidInOrder(heard, { "Well, that settles it!", "I knew all the moves.", "When you finish your KANTO" },
    "won: the defeat line, the line after, the POKéDEX")
  L.check(L.said(heard, "SCIENTIST LOUIE would like to battle!"), "announced as SCIENTIST LOUIE")
  L.check(beaten(), "the trainer is marked beaten")
  local again = hear(MAKER[1], MAKER[2], MAKER[3], "again", { "I made this game!", "I knew all the moves." })
  L.check(not L.said(again, ASK[1]) and not Battle.isActive(), "no second challenge")

  -- the room at the earlier points of the story (states set here)
  local function at(scene, lockout)
    ctx.setVar("VAR_RECLAMATION_SCENE", scene)
    ctx.setFlag("FLAG_LOCKOUT_ACTIVE", lockout)
  end
  at(0, false)
  hear(MAKER[1], MAKER[2], MAKER[3], "before-hint", { "I made this game!", "Come back and see me when" })
  hear(0, 11, "up", "before-silent", { "..." })
  at(1, false)
  hear(MAKER[1], MAKER[2], MAKER[3], "during-no-challenge", { "I made this game!" })
  at(1, true)
  hear(0, 11, "up", "lockout-person-a", { "MAX: Hey! You're not supposed", "Cheater!" })
  hear(MAKER[1], MAKER[2], MAKER[3], "lockout-maker", { "I made this game!", "When you finish your KANTO" })
  at(7, false)

  -- the diploma, with a finished KANTO POKeDEX
  for i = 1, 150 do Dex.setCaught(L.session().dex, i) end
  talk(MAKER[1], MAKER[2], MAKER[3])
  L.through(function() return Diploma.isOpen() end, "a", 3000, true)
  if L.check(Diploma.isOpen(), "the diploma is shown") then
    L.wait(90)
    shot("diploma")
    for _ = 1, 600 do if not Diploma.isOpen() then break end L.tap("a") L.wait(20) end
  end
  done()
  L.check(not Diploma.isOpen() and not L.busy(), "the diploma closes")
  L.saidInOrder(L.lines(), { "Wow! Excellent!" }, "the diploma's words")

  L.finish()
end
