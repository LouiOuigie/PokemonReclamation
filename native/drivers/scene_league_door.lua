-- scene: league-door (the Plateau's attendant once both Leagues are open, and what lies behind each)
-- Starts: scenario magnettrain (the Reclamation won), placed inside the door of the Plateau's
-- Pokemon Center, then goes on by playing.
-- Covers: the attendant's question at the door (4,2) and when spoken to, both answers, B ignored,
-- not asked twice in a visit; JOHTO: the four rooms with their rematch teams, SILVER's rematch
-- team, OAK, the Hall of Fame and where the player comes to; KANTO: FireRed's Elite Four with
-- their rematch teams (the story's Sevii Islands are done), the Champion BLUE's rematch team, up to the Hall of Fame screen.
-- Does not cover: Kanto's Hall of Fame screen to its end and the credits (FireRed's own);
-- FireRed's first teams (not reachable after the Reclamation); the Masters League (another driver's).
-- Run: tools/native.py run scene_league_door    pictures: tools/native.py sheet .tbd/native/scene_league_door
local root = os.getenv("TBD_ROOT")

return function(game)
  _G.TBD_LEAGUE_LIBRARY = true
  local build = dofile(root .. "/native/drivers/scene_johto_league.lua")
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_league_door")
  local Player = require("src.core.game3.player")
  local Map = require("src.core.game3.map")
  local Battle = require("src.core.game3.battle")
  local Transition = require("src.core.game3.battle_transition")
  local Choice = require("src.ui.game3.choice")
  local HallOfFame = require("src.ui.game3.hall_of_fame")
  local Pokemon = require("src.core.game3.pokemon")
  if not L.startScenario("magnettrain") then return L.finish() end
  local ctx = L.tbd().ctx
  local shots = 0
  local function shot(name) shots = shots + 1; L.shot(("%03d-%s.png"):format(shots, name)) end
  local P = build(game, L, shot)
  local CENTER = "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F"

  ---------------------------------------------------------------- the attendant
  local QUESTION = "Which ELITE FOUR will you face?"
  local WORDS = {
    johto = { "The JOHTO ELITE FOUR are waiting.", "beat them. Good luck!" },
    kanto = { "The KANTO ELITE FOUR are waiting." },
  }
  -- With the question on the way: waits for the two choices, picks one, reads the answer.
  local function choose(which, tag)
    for _ = 1, 600 do if Choice.isOpen() then break end L.wait(1) end
    L.wait(10)
    L.check(Choice.isOpen(), tag .. ": the choice is up")
    shot(tag .. "-question")
    L.tap("b")
    L.wait(20)
    L.check(Choice.isOpen(), tag .. ": B does not close the choice")
    if which == "kanto" then L.tap("down") L.wait(10) end
    shot(tag .. "-" .. which)
    L.tap("a")
    L.untilText("ELITE FOUR are waiting", "a", 600)
    shot(tag .. "-" .. which .. "-answer")
    P.done()
    local heard = L.lines()
    L.check(L.said(heard, "Welcome back, LOUIE.") and L.said(heard, QUESTION), tag .. ": the question")
    L.saidInOrder(heard, WORDS[which], tag .. ": the answer, " .. which)
  end
  local function atTheDoor(which, tag)
    L.goTo(4, 3)
    L.lines()
    L.step("up")
    L.untilText(QUESTION, "a", 600)
    L.check(P.at(CENTER, 4, 2), tag .. ": asked on stepping up to the door: " .. L.where())
    choose(which, tag)
  end
  local function throughDoor(map)
    L.goTo(4, 2)
    L.step("up")
    L.settle(300)
    return L.check(L.session().map == map, "the door leads to " .. map .. ": " .. L.where())
  end

  -- HP and PP back between battles, as a player's items would
  local function rest()
    for _, mon in ipairs(L.session().party) do
      mon.hp, mon.status = mon.maxHp, nil
      for i, max in ipairs(mon.maxPp or {}) do mon.pp[i] = max end
    end
  end

  ---------------------------------------------------------------- the two Leagues
  -- Placed inside the Center's door: flying in would play the summit scene of the Masters League
  -- (another driver's), which changes what the attendant asks.
  Map.load(nil, game, CENTER, { x = 11, y = 15, facing = "up" })
  L.wait(60)
  if not L.check(L.session().map == CENTER, "in the Plateau's Pokemon Center: " .. L.where()) then return L.finish() end
  L.check(not ctx.flag("FLAG_LOCKOUT_ACTIVE") and ctx.flag("FLAG_BEAT_JOHTO_LEAGUE"), "both Leagues are open")
  shot("lobby")
  L.check(P.spot(4) == "5,3 down", "the attendant stands beside the door: " .. P.spot(4))
  atTheDoor("kanto", "trigger")
  -- not asked again this visit
  L.goTo(4, 3)
  L.lines()
  L.step("up")
  L.settle(60)
  L.check(P.at(CENTER, 4, 2) and not L.event() and #L.lines() == 0, "stepping up again asks nothing")
  -- spoken to
  L.goTo(5, 4)
  L.face("up")
  L.lines()
  L.tap("a")
  L.untilText(QUESTION, "a", 600)
  choose("johto", "spoken-to")

  if not throughDoor("FR_JOHTO_LEAGUE_WILLS_ROOM") then return L.finish() end
  for i = 1, 4 do rest() if not P.room(i, "win", false, true) then return L.finish() end end
  rest()
  if not P.champion("win", false, true) then return L.finish() end
  if not P.hallOfFame(false) then return L.finish() end
  shot("back-from-johto")

  -- KANTO: FireRed's League, asked for at the door on the new visit
  atTheDoor("kanto", "second-visit")
  if not throughDoor("FR_POKEMON_LEAGUE_LORELEIS_ROOM") then return L.finish() end
  local KANTO = {
    { key = "lorelei", name = "ELITE FOUR LORELEI", map = "FR_POKEMON_LEAGUE_LORELEIS_ROOM", x = 6, y = 5, door = { 6, 2 },
      team = "DEWGONG 64, CLOYSTER 63, PILOSWINE 63, JYNX 66, LAPRAS 66" },
    { key = "bruno", name = "ELITE FOUR BRUNO", map = "FR_POKEMON_LEAGUE_BRUNOS_ROOM", x = 6, y = 5, door = { 6, 2 },
      team = "STEELIX 65, HITMONCHAN 65, HITMONLEE 65, STEELIX 66, MACHAMP 68" },
    { key = "agatha", name = "ELITE FOUR AGATHA", map = "FR_POKEMON_LEAGUE_AGATHAS_ROOM", x = 6, y = 5, door = { 6, 2 },
      team = "GENGAR 66, CROBAT 66, MISDREAVUS 65, ARBOK 68, GENGAR 70" },
    { key = "lance", name = "ELITE FOUR LANCE", map = "FR_POKEMON_LEAGUE_LANCES_ROOM", x = 6, y = 8, door = { 6, 5 },
      team = "GYARADOS 68, DRAGONITE 66, KINGDRA 66, AERODACTYL 70, DRAGONITE 72" },
  }
  local function battle(row)
    L.through(function() return Transition.isActive() or Battle.isActive() end, "a", 4000, true)
    local st, pic = L.trainerOpening()
    if not L.check(st ~= nil, row.key .. ": the battle opens") then return false end
    shot(row.key .. "-battle-opens")
    L.check(P.team(st.foeParty) == row.team, ("%s: FireRed's rematch team (%s), picture %s"):format(row.key, P.team(st.foeParty), tostring(pic)))
    L.winBattle()
    return true
  end
  for _, row in ipairs(KANTO) do
    P.lines() -- what was said on the way in
    L.settle(1500)
    L.check(L.session().map == row.map, row.key .. ": in the room: " .. L.where())
    shot(row.key .. "-room")
    if not L.event() then
      L.goTo(row.x, row.y + 1)
      L.face("up")
      L.tap("a")
    end
    rest()
    if not battle(row) then return L.finish() end
    P.done()
    L.check(L.said(P.lines(), row.name .. " would like to battle!"), row.key .. ": announced as " .. row.name)
    L.goTo(row.door[1], row.door[2] + 1)
    L.step("up")
    L.settle(300)
    L.check(L.session().map ~= row.map, row.key .. ": the door leads on: " .. L.where())
  end
  local starter = ctx.var("VAR_STARTER_MON")
  local champion = { key = "champion", team = ({
    [0] = "HERACROSS 72, ALAKAZAM 73, TYRANITAR 72, EXEGGUTOR 73, GYARADOS 73, CHARIZARD 75" })[starter] }
  L.check(L.session().map == "FR_POKEMON_LEAGUE_CHAMPIONS_ROOM", "in Kanto's Champion's room: " .. L.where())
  rest()
  if not battle(champion) then return L.finish() end
  L.through(function() return HallOfFame.isOpen() end, "a", 12000, true)
  local heard = P.lines()
  L.check(L.said(heard, "CHAMPION BLUE would like to battle!"), "Kanto's Champion is BLUE (VAR_STARTER_MON " .. starter .. ")")
  if L.check(HallOfFame.isOpen() and L.session().map == "FR_POKEMON_LEAGUE_HALL_OF_FAME", "Kanto's Hall of Fame screen opens: " .. L.where()) then
    L.wait(120)
    shot("kanto-hall-of-fame")
  end
  L.finish()
end
