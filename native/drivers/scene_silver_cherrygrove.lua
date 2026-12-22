-- scene: silver-cherrygrove
-- Silver's ambush at Cherrygrove's east end on the way back from Mr. Pokemon
-- (game/data/maps/CherrygroveCity/scripts.inc, CherrygroveCity_EventScript_SilverAmbush*).
-- Starts: `elmslab` advanced to the end of the errand (exports.startAfterErrand:
-- in Mr. Pokemon's house after Elm's call); from there on foot out of his door,
-- down Route 30 and through Cherrygrove to the lane. scene_elms_lab reaches the
-- same ambush by playing everything before it.
-- Three new games, one per starter, so each of Silver's three parties is met:
--   CYNDAQUIL  the lane's top row, won (Silver has CHIKORITA)
--   TOTODILE   the bottom row, won (CYNDAQUIL)
--   CHIKORITA  the top row, LOST (TOTODILE): the ROM hack's rule is a white-out
--              like any trainer battle, to Elm's lab, where Elm heals the party;
--              then what the lab does next, and the ambush again.
-- Also: the names in the battle (??? until his card falls), and the name given
-- to the officer afterwards (the lab scene after a won ambush).
-- Run: tools/native.py run scene_silver_cherrygrove     Look: tools/native.py sheet .tbd/native/scene_silver_cherrygrove
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_silver_cherrygrove")
  local Player = require("src.core.game3.player")
  local Message = require("src.ui.game3.message")
  local Battle = require("src.core.game3.battle")
  local BattleUi = require("src.core.game3.battle.ui")
  local Objects = require("src.core.game3.objects")
  local Pokemon = require("src.core.game3.pokemon")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Encounters = require("src.core.game3.encounters")
  local Collision = require("src.core.game3.collision")
  local Audio = require("src.core.game3.audio")
  local Rush = require("src.ui.game3.whiteout_rush")
  local Trainers = require("src.core.game3.scripting.trainers")

  os.execute(('rm -f "%s"/[0-9]*.png "%s"/stuck*.png'):format(os.getenv("POKEPORT_SHOT_DIR"), os.getenv("POKEPORT_SHOT_DIR")))
  if not L.boot("new") then return L.finish() end
  local ctx = L.tbd().ctx
  local C = ctx.C
  L.tbd().DayNight.override = 12
  Encounters.onStep = function() return nil end -- no wild Pokemon on the walks

  local LAB = "FR_NEW_BARK_TOWN_ELMS_LAB"
  local shots, run = 0, 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%d%02d-%s.png"):format(run, shots, name))
  end
  local function sess() return L.session() end
  local function quiet() return not L.event() and not L.busy() and not Rush.isActive() end
  local function song() local c = Audio.currentSong() return tonumber(type(c) == "table" and c.id or c) end
  local function at(localId)
    local o = Objects._byId[localId]
    if not o or o.hidden or not o.visible then return "gone" end
    return ("%d,%d %s"):format(o.cellX, o.cellY, tostring(o.facing))
  end
  local function inOrder(lines, needles, label)
    local text, from, missing = table.concat(lines, " "):gsub("\\p", ""):gsub("%s+", " "), 1, nil
    for _, needle in ipairs(needles) do
      local _, to = text:find(needle, from, true)
      if not to then missing = needle break end
      from = to + 1
    end
    if L.check(missing == nil, label .. (missing and (": missing \"" .. missing .. "\"") or "")) then return true end
    for _, line in ipairs(lines) do L.note("said: " .. line:gsub("\n", " / ")) end
  end
  local function join(a, b)
    for _, line in ipairs(b) do a[#a + 1] = line end
    return a
  end
  local function play(label, stop, midway)
    L.throughPages(stop or quiet, "a", function() shot(label) end, 9000, midway)
    return L.lines()
  end
  local function arrive(map, label)
    L.settle()
    L.wait(50)
    return L.check(sess().map == map, ("%s: at %s"):format(label, L.where()))
  end

  local SILVER = 5 -- LOCALID_CHERRYGROVE_SILVER
  local CASES = {
    { starter = 0, mine = "CYNDAQUIL", his = "CHIKORITA", row = 14, how = "win" },
    { starter = 1, mine = "TOTODILE", his = "CYNDAQUIL", row = 15, how = "win" },
    { starter = 2, mine = "CHIKORITA", his = "TOTODILE", row = 14, how = "lose" },
  }

  -- From Mr. Pokemon's house to the tile west of the trigger in the lane's `row`.
  local function toTheLane(tag, row)
    L.goTo(4, 8)
    L.step("down")
    arrive("FR_ROUTE_30", tag .. "out of Mr. Pokemon's door")
    local south
    for x = 0, 25 do
      if Collision.canEnter(game, x, 55, { fromX = x, fromY = 54, dir = "down", elevation = Player.currentElevation })
          and L.goTo(x, 55, true) == "there" then south = x break end
    end
    L.step("down")
    arrive("FR_CHERRYGROVE_CITY", tag .. "south of Route 30")
    L.check(at(SILVER) == "gone", tag .. "Silver is not to be seen before the ambush: " .. at(SILVER))
    L.check(L.goTo(37, row) == "there", tag .. "west of the lane's end without anything happening: " .. L.where())
  end

  -- The ambush from the step onto the trigger to the battle's first command.
  local function ambush(tag, c)
    local trainer = C.trainers["TRAINER_SILVER_CHERRYGROVE_" .. c.his]
    L.step("right")
    for _ = 1, 200 do if L.event() then break end L.wait(1) end
    L.check(L.event() and Player.cellX == 38 and Player.cellY == c.row, tag .. "the step onto 38," .. c.row .. " starts the scene: " .. L.where())
    for _ = 1, 400 do if Objects._byId[SILVER] and Objects._byId[SILVER].moving then break end L.wait(1) end
    L.wait(40)
    shot("silver-walks-in")
    L.check(song() == C.songs.MUS_ENCOUNTER_JOHTO_RIVAL, tag .. "the rival's encounter music plays: song " .. tostring(song()))
    local lines = play("silver-before", function() return Battle.isActive() end, true)
    inOrder(lines, { "… … …", "You got a POKéMON at the LAB.", "What a waste. A wimp like you.", "… … …", "Don't you get what I'm saying?",
      "Well, I too have a good POKéMON. I'll show you what I mean!" }, tag .. "Silver before the battle")
    L.check(at(SILVER) == ("39,%d left"):format(c.row) and Player.facing == "right",
      ("%sSilver stands east of the player, face to face: %s, player %s"):format(tag, at(SILVER), tostring(Player.facing)))
    -- the battle's opening
    local st = L.trainerOpening()
    if not L.check(st ~= nil, tag .. "the battle began") then return end
    shot("battle-opens")
    local row = Trainers.get(trainer) or {}
    L.check(row.name == "???", tag .. "the trainer is named ??? (his name is not known yet): " .. tostring(row.name))
    -- pokemon.c, GetBattleBGM: the rival theme is for trainers NAMED Silver; as ??? he gets the ordinary one
    L.check(song() == C.songs.MUS_VS_TRAINER, tag .. "the battle plays MUS_VS_TRAINER: song " .. tostring(song()))
    if not L.toCommand() then return L.check(false, tag .. "the battle reached its first command") end
    shot("battle-command")
    st = L.battle()
    local foe = st.enemy.mon
    L.check(L.foeName() == c.his and foe.level == 5, ("%sSilver's Pokemon is %s Lv5: %s Lv%d"):format(tag, c.his, L.foeName(), foe.level))
    local ivs = foe.ivs or {}
    L.note(("%sSilver's %s: %d HP, IVs hp %s atk %s"):format(tag, c.his, foe.maxHp, tostring(ivs.hp), tostring(ivs.atk)))
    return trainer
  end

  local function fight(how)
    local turns = 0
    while (turns == 0 and L.atCommand()) or L.toCommand() do
      turns = turns + 1
      local st = L.battle()
      if how == "win" then
        if st.player.mon.hp <= 11 then st.player.mon.hp = st.player.mon.maxHp end -- a critical hit takes 10
        L.useMove(1)
      else
        L.useMove(2) -- GROWL: no damage, so the battle is lost in its own time
      end
      if turns > 80 then L.check(false, "the battle ended within 80 turns") break end
    end
    L.note(("the battle took %d turns"):format(turns))
    return L.lines()
  end

  for i, c in ipairs(CASES) do
    run, shots = i, 0
    local tag = c.mine .. ": "
    if i > 1 then
      L.tbd().freshGame()
      for _ = 1, 4000 do if game.phase == "field" and #sess().party == 0 then break end L.wait(1) end
      L.wait(30)
    end
    L.tbd().startAfterErrand(c.starter)
    L.wait(40)
    L.check(sess().map == "FR_ROUTE_30_MR_POKEMONS_HOUSE" and not L.event(), tag .. "in Mr. Pokemon's house after the errand, nothing plays: " .. L.where())
    L.check(sess().healMap == LAB and sess().healX == 6 and sess().healY == 4,
      ("%sa white-out leads to the tile in front of Elm: %s %s,%s"):format(tag, tostring(sess().healMap), tostring(sess().healX), tostring(sess().healY)))
    toTheLane(tag, c.row)
    shot("the-lane")
    local trainer = ambush(tag, c)
    if not trainer then return L.finish() end
    local money = sess().money
    local lines = fight(c.how)
    L.check(L.said(lines, "POKéMON TRAINER ???") and not L.said(lines, "SILVER"), tag .. "the battle's text calls him POKéMON TRAINER ???, never SILVER")
    for _, line in ipairs(lines) do if line:find("???", 1, true) then L.note(tag .. "battle text: " .. line:gsub("\n", " / ")) end end

    if c.how == "win" then
      L.check(L.said(lines, "Humph. Are you happy you won?"), tag .. "Silver's words on losing")
      lines = join(lines, play("silver-after"))
      inOrder(lines, { "… … …", "You want to know who I am?", "I'm going to be the world's greatest POKéMON TRAINER.",
        "Something fell from his pocket. It's a TRAINER CARD.", "The name on it reads SILVER.", "Give that back! That's mine!",
        "…You saw my name, didn't you." }, tag .. "Silver after the battle, the card and his name")
      L.check(sess().money > money, ("%sprize money: %d to %d"):format(tag, money, sess().money))
      L.check(sess().map == "FR_CHERRYGROVE_CITY" and Player.cellX == 38 and Player.cellY == c.row, tag .. "the player has not moved: " .. L.where())
      L.check(ctx.var("VAR_MAP_SCENE_CHERRYGROVE_CITY") == 2 and at(SILVER) == "gone" and ctx.flag("FLAG_HIDE_CHERRYGROVE_CITY_SILVER"),
        tag .. "Cherrygrove scene 2, Silver gone: " .. at(SILVER))
      L.check(Flags.isTrainerDefeated(Space.store, trainer) == true, tag .. "TRAINER_SILVER_CHERRYGROVE_" .. c.his .. " is beaten")
      for n = 1, 20 do L.wait(30) if song() == C.songs.MUS_CHERRYGROVE_CITY then break end end -- fadedefaultbgm
      L.check(song() == C.songs.MUS_CHERRYGROVE_CITY, tag .. "the town's music is back: song " .. tostring(song()))
      shot("silver-gone")
      -- the lane is free now: walk off and on the trigger again
      L.step("left")
      L.step("right")
      L.wait(20)
      L.check(not L.event() and at(SILVER) == "gone", tag .. "the ambush does not happen twice")
      if i == 1 then
        -- the consequence in the lab: the name the player gives the officer
        L.goTo(41, c.row)
        L.step("right")
        arrive("FR_ROUTE_29", tag .. "east of Cherrygrove")
        L.goTo(59, 12)
        L.step("right")
        arrive("FR_NEW_BARK_TOWN", tag .. "east of Route 29")
        L.goTo(6, 8)
        L.step("up")
        lines = play("lab", function() return ctx.var("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB") == 5 end)
        inOrder(lines, { "A red-haired boy was seen running west. You came from that way.", "You battled him? Did you happen to get his name?",
          "LOUIE told the OFFICER the name on the boy's TRAINER CARD: SILVER.", "OFFICER: SILVER. Got it." }, tag .. "in the lab the player gives the officer the name SILVER")
      end
    else
      -- The ROM hack's rule (the comment above CherrygroveCity_EventScript_BattleSilver*):
      -- a loss whites out like any trainer battle.
      L.check(L.said(lines, "whited out") or L.said(lines, "out of usable"), tag .. "the battle ends in a white-out")
      for _ = 1, 1500 do if Rush.isActive() and Rush.phase() == "wait" then break end L.wait(1) end
      L.check(Rush.isActive(), tag .. "the white-out screen came")
      L.wait(10)
      shot("white-out-text")
      local text = tostring(Rush.text()):gsub("%s+", " ")
      L.check(text:find("LOUIE scurried back to PROF. ELM's LAB, protecting the exhausted and fainted POKéMON from further harm", 1, true) ~= nil,
        tag .. "the white-out text is the lab's: " .. text)
      L.tap("a")
      -- Elm's words come first, with the player in front of him: the lab's own
      -- ON_FRAME waits for the healing script, as on the GBA.
      lines = play("after-white-out", function() return L.said({ tostring(Message.currentPage() or "") }, "Let me see to your") and not Message.isTyping() end, true)
      L.check(Player.cellX == 6 and Player.cellY == 4 and Player.facing == "up", tag .. "while Elm heals, the player stands in front of him: " .. L.where())
      lines = join(lines, play("after-white-out", function() return not Rush.isActive() and quiet() end))
      L.check(sess().map == LAB, tag .. "the white-out leads to the lab: " .. L.where())
      L.check(sess().party[1].hp == sess().party[1].maxHp, tag .. "the party is healed")
      L.check(sess().money < money, ("%smoney is lost, as in any white-out: %d to %d"):format(tag, money, sess().money))
      L.check(ctx.var("VAR_MAP_SCENE_CHERRYGROVE_CITY") == 1 and not Flags.isTrainerDefeated(Space.store, trainer),
        tag .. "Cherrygrove's scene is still 1 and Silver unbeaten: the ambush waits")
      -- KNOWN PROBLEM, recorded and not asserted. The lab's scene is 4 at this point, so
      -- its ON_FRAME script (the break-in) runs on the white-out's arrival at (6, 4) and
      -- walks the player 8 tiles up from there, off the map. The ROM hack's scripts say
      -- the same (NewBarkTown_ElmsLab_OnFrame has no check for how the lab was entered).
      for _, line in ipairs(lines) do L.note(tag .. "in the lab: " .. line:gsub("\n", " / ")) end
      L.note(("%sKNOWN PROBLEM after losing to Silver: the break-in scene played on the white-out's arrival; player at %s facing %s, lab scene %d, officer %s, EGG flag %s"):format(
        tag, L.where(), tostring(Player.facing), ctx.var("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB"), at(6), tostring(ctx.flag("FLAG_GOT_MYSTERY_EGG"))))
      shot("lab-after-white-out")
      L.note(tag .. "one step down from there moves the player: " .. tostring(L.step("down")) .. ", now at " .. L.where())
    end
  end
  L.finish()
end
