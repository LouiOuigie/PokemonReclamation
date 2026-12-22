-- scene: max-slowpoke-well (Executive Max at the Slowpoke Well with the Stolen Party; waking in Azalea)
-- Starts: scenario azaleatown (outside Azalea's POKeMON CENTER, the Rockets holding the well).
--   lose           the scene as it is meant to go, by walking and button presses only: the well
--                  guard and the Gym's Rocket, KURT at home (he leaves for the well), GOLD at the
--                  foot of the well, KURT below, the three grunts, MAX with the Stolen Party (the
--                  battle is fought with no cheat and lost), MAX's mockery, waking in the POKeMON
--                  CENTER, the town and the well without Rockets, KURT's NET BALL; leaving and
--                  returning; SAVE
--   lose-continue  CONTINUE: the same world
--   win            a new game: the same road with fewer stops, one of the stolen Pokemon made
--                  shiny and renamed beforehand, MAX beaten (his Pokemon put at 1 HP), his
--                  retreat, no wake-up scene, KURT's thanks; SAVE
--   win-continue   CONTINUE: the same world
-- Does not cover: the well's lower floor (the ROM hack has none), a full bag at KURT's.
-- Run: tools/native.py run scene_slowpoke_well     pictures: tools/native.py sheet .tbd/native/scene_slowpoke_well
-- phases: lose lose-continue win win-continue
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_slowpoke_well-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Message = require("src.ui.game3.message")
  local Fade = require("src.ui.game3.fade")
  local Battle = require("src.core.game3.battle")
  local Ui = require("src.core.game3.battle.ui")
  local Pokemon = require("src.core.game3.pokemon")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Bag = require("src.core.game3.bag")
  local PartyMenu = require("src.ui.game3.party_menu")
  local Audio = require("src.core.game3.audio")
  local ctx, C, G

  local TOWN, HOUSE, WELL, CENTER, GYM = "FR_AZALEA_TOWN", "FR_AZALEA_TOWN_KURTS_HOUSE", "FR_SLOWPOKE_WELL_B1F",
    "FR_AZALEA_TOWN_POKEMON_CENTER_1F", "FR_AZALEA_TOWN_GYM"
  local PHASES = { lose = 1, ["lose-continue"] = 2, win = 3, ["win-continue"] = 4 }
  local shots = 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%d%02d-%s.png"):format(PHASES[phase], shots, name))
  end
  local function at(map, x, y) return L.session().map == map and (not x or (Player.cellX == x and Player.cellY == y)) end
  local function name(mon) return (mon.nickname and mon.nickname ~= "") and mon.nickname or Pokemon.name(mon.species) end
  local function team(party)
    local out = {}
    for i, mon in ipairs(party) do out[i] = name(mon) .. " " .. mon.level end
    return table.concat(out, ", ")
  end
  local function gfx(eo) return tonumber(eo.def and (eo.def.graphics or eo.def.graphicsId)) or tonumber(eo.graphicsId) end
  -- The people on this map who can be seen, by picture: "ROCKET_M@34,6 ..."
  local function people(kind)
    local out = {}
    for _, lid in ipairs(Objects._order) do
      local eo = Objects._byId[lid]
      if eo and eo.visible and not eo.hidden and (not kind or gfx(eo) == G[kind]) then
        out[#out + 1] = ("%d,%d"):format(eo.cellX, eo.cellY)
      end
    end
    table.sort(out)
    return table.concat(out, " ")
  end
  local function quiet() return not L.event() and not L.busy() end
  local function talk(answer, limit) return L.through(quiet, answer, limit) end
  local function notes(lines) for _, l in ipairs(lines) do L.note("said: " .. tostring(l):gsub("\n", " / ")) end end
  local function song()
    local current = Audio.currentSong and Audio.currentSong()
    return tonumber(type(current) == "table" and current.id or current)
  end

  local function logSays(needle)
    for _, line in ipairs(Ui.log()) do
      if tostring(line):gsub("\n", " "):find(needle, 1, true) then return true end
    end
    return false
  end
  local heard = {} -- what was said on the way (trainers who saw the player)
  local function keep() for _, l in ipairs(L.lines()) do heard[#heard + 1] = l end end
  local function handleEvent()
    L.through(function() return Battle.isActive() or not L.event() end, "a", 3000, true)
    if Battle.isActive() then
      L.winBattle()
      talk()
    end
    L.settle()
    keep()
  end
  local function travel(tx, ty)
    for _ = 1, 12 do
      local r = L.goTo(tx, ty, true)
      if r == "there" or r == "map" then L.settle() return r end
      if r == "event" then handleEvent() else L.wait(30) end
    end
    L.shot("stuck-walk.png")
    return L.check(false, ("walked to %d,%d (at %s)"):format(tx, ty, L.where()))
  end
  local function door(x, y, direction, wantMap)
    travel(x, y)
    L.step(direction)
    if not at(wantMap) then L.step(direction) end
    L.settle()
    return L.check(at(wantMap), ("went %s from %d,%d into %s (at %s)"):format(direction, x, y, wantMap, L.where()))
  end
  -- Walk next to the person at x,y, face them and press A. `from`: where to stand.
  local function speakTo(x, y, fromX, fromY)
    travel(fromX, fromY)
    L.face(fromX < x and "right" or fromX > x and "left" or fromY < y and "down" or "up")
    L.wait(6)
    L.lines()
    L.tap("a")
    L.wait(12)
  end
  local function says(x, y, fromX, fromY, needles, label, picture)
    speakTo(x, y, fromX, fromY)
    if not L.check(Message.isOpen() or L.event(), label .. ": answers") then return end
    if picture then
      L.untilText(needles[1])
      shot(picture)
    end
    talk()
    return L.saidInOrder(L.lines(), needles, label)
  end

  ------------------------------------------------------------------ the words (game/data/maps/*/text.inc)
  local GUARD = { "What do you want, kid?", "The WELL is off-limits. We're, uh, making sure nobody falls in.", "Yeah. That's it. Now scram!" }
  local GYM_ROCKET = { "Do you know about SLOWPOKETAIL? I heard it's tasty!", "Aren't you glad I told you that?", "Now go away. The GYM's closed." }
  local KURT_LEAVES = { "KURT: Hm? Who are you?", "LOUIE, eh? You want me to make", "have to wait.",
    "Do you know TEAM ROCKET? Ah, don't worry. I'll tell you anyhow.", "They're a gang of thugs who use POKéMON for their dirty work.",
    "They're at the WELL right now, cutting off SLOWPOKETAILS to sell!", "I won't stand for it! I'll go and give them a lesson in pain!",
    "Hang on, SLOWPOKE! Old KURT is on his way!" }
  local GOLD_WARNS = { "GOLD: LOUIE! You came down here too?", "Listen, be careful. The guy in", "other ROCKETS.",
    "He sent out a CHARIZARD, and it", "could even land a hit.", "He kept bragging that he took it off some KANTO CHAMPION…",
    "…LOUIE? That wasn't… Was that your POKéMON?", "Then you know what you're up against. Don't do anything crazy!",
    "I've got to get my team to the POKéMON CENTER. See you up top!" }
  local KURT_FELL = { "KURT: Hey there, LOUIE!", "The guard up top took off when I shouted at him.", "But then I took a tumble down the",
    "back, so I can't move.", "Rats! If I were fit, my POKéMON would have punished them…", "Ah, it can't be helped.", "are in my place!" }
  local GRUNTS = { "taking it out on you!", "Arrgh! This is NOT my day!", "Quit taking SLOWPOKETAILS?", "Too strong…",
    "Stop taking TAILS?", "You rotten brat!" }
  local MAX_INTRO = { "MAX: Well, well. If it isn't the great KANTO CHAMPION.", "Crawling down a WELL after us,", "POKéMON. How the mighty fall.",
    "Remember your CHARIZARD? It takes orders from me now.", "Let's see if it remembers you!" }
  local MAX_MOCKS = { "MAX: Ha! This is the team that beat the ELITE FOUR?", "Without you holding them back, they're finally worth something.",
    "We've got all the SLOWPOKETAILS we need anyway. Pull out, everyone!", "Run along home, CHAMPION. Oh, wait. You can't." }
  local MAX_RETREATS = { "MAX: …Tch. Lucky.", "Don't get comfortable, CHAMPION. Your POKéMON are still mine.",
    "We've got what we came for. Pull out, everyone!" }
  local WAKE_UP = { "Oh, you're awake!", "Some people from town carried you up out of the SLOWPOKE WELL.", "Don't worry, your POKéMON are fully healed.",
    "They say TEAM ROCKET cleared out", "you, too." }
  local KURT_THANKS = { "KURT: LOUIE! You're up and about. Good!", "You stood up to that ROCKET boss when I couldn't even stand up.",
    "Whatever you did, they've cleared out, and the SLOWPOKE are safe.", "I like your style! Take this, with an old craftsman's thanks.",
    "LOUIE received a NET BALL from KURT.", "KURT: That BALL works best on", "and on BUG POKéMON too.",
    "Speaking of BUGS, this town's GYM LEADER knows them inside out." }
  local STOLEN = "BLAZE 74, LAPRAS 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66"

  ------------------------------------------------------------------ the road to MAX
  local function start()
    ctx = L.tbd().ctx
    C = ctx.C
    G = {}
    for k, v in pairs(C.event_objects) do
      local short = k:match("^OBJ_EVENT_GFX_(.+)$")
      if short then G[short] = v end
    end
  end

  -- KURT at home: his speech, and he is gone when the screen comes back.
  local function kurtLeaves(label)
    door(8, 8, "up", HOUSE)
    L.check(people("OLD_MAN_1") == "3,3" and people("SLOWPOKE") == "" and people("LITTLE_GIRL") ~= "",
      label .. ": KURT and his granddaughter are at home, no SLOWPOKE (" .. people() .. ")")
    speakTo(3, 3, 3, 4)
    L.untilText("Who are you?")
    shot(label .. "-kurt-at-home")
    local dark = false
    L.through(function()
      if Fade.isActive() and not Message.isOpen() and not dark then dark = true end
      return quiet()
    end, "a")
    L.saidInOrder(L.lines(), KURT_LEAVES, label .. ": KURT's speech about the Rockets at the well")
    shot(label .. "-kurt-gone")
    L.check(dark, label .. ": the screen went dark while he left")
    L.check(people("OLD_MAN_1") == "" and ctx.var("VAR_MAP_SCENE_AZALEA_TOWN") == 1 and ctx.flag("FLAG_HIDE_KURTS_HOUSE_KURT")
      and ctx.flag("FLAG_HIDE_AZALEA_TOWN_WELL_GUARD") and not ctx.flag("FLAG_HIDE_SLOWPOKE_WELL_KURT") and not ctx.flag("FLAG_HIDE_SLOWPOKE_WELL_GOLD"),
      label .. ": KURT has left for the well; its guard, KURT and GOLD are set for the visit (VAR_MAP_SCENE_AZALEA_TOWN 1)")
  end

  -- Down the well: GOLD's warning plays by itself at the foot of the ladder.
  local function goldWarns(label)
    travel(34, 6)
    L.lines()
    L.step("up")
    for _ = 1, 600 do if at(WELL) and not Fade.isActive() then break end L.wait(1) end
    L.check(at(WELL, 20, 19), label .. ": down the well, at the foot of the ladder: " .. L.where())
    -- he notices the player (!), walks over, and stops beside them
    local walking
    for _ = 1, 900 do
      local eo = Objects.at(21, 17) or Objects.at(21, 18)
      if eo and not walking then walking = true; shot(label .. "-gold-walks-over") end
      if Message.isOpen() then break end
      L.wait(1)
    end
    L.untilText("You came down")
    shot(label .. "-gold-warns")
    L.check(people("GOLD") == "21,19" and Objects.at(21, 19).facing == "left" and Player.facing == "right",
      ("%s: GOLD stands beside the player, face to face (GOLD %s %s, player %s)"):format(label, people("GOLD"),
        tostring(Objects.at(21, 19) and Objects.at(21, 19).facing), tostring(Player.facing)))
    L.check(people("OLD_MAN_1") == "18,16", label .. ": KURT lies in the well (" .. people("OLD_MAN_1") .. ")")
    L.untilText("CHARIZARD")
    shot(label .. "-gold-names-the-lead")
    talk()
    L.saidInOrder(L.lines(), GOLD_WARNS, label .. ": GOLD's warning, naming the Stolen Party's lead")
    shot(label .. "-gold-left")
    L.check(people("GOLD") == "" and ctx.flag("FLAG_HIDE_SLOWPOKE_WELL_GOLD") and ctx.var("VAR_MAP_SCENE_SLOWPOKE_WELL_B1F") == 1,
      label .. ": GOLD has gone up (VAR_MAP_SCENE_SLOWPOKE_WELL_B1F 1)")
  end

  -- MAX's battle from its opening; returns the battle's state at the opening.
  local function maxOpens(label)
    local st, pic = L.trainerOpening()
    shot(label .. "-max-battle-opens")
    if not L.check(st ~= nil, label .. ": the battle opens with MAX standing") then return end
    L.check(pic == 161, ("%s: MAX wears picture 161 (%s)"):format(label, tostring(pic)))
    local lines = L.lines()
    L.check(L.said(lines, "TEAM ROCKET MAX would like to battle!"), label .. ": he is announced as TEAM ROCKET MAX")
    if not L.said(lines, "TEAM ROCKET MAX would like to battle!") then notes(lines) end
    return st
  end
  -- Max's party in battle against what the Theft took, in the Theft's order.
  local function isStolenParty(st, label)
    local stolen = ctx.state().stolen.party
    L.check(#st.foeParty == #stolen, ("%s: MAX has %d Pokemon, the Theft took %d"):format(label, #st.foeParty, #stolen))
    for i, mon in ipairs(st.foeParty) do
      local src = stolen[i] or {}
      L.check(mon.species == src.species and mon.level == src.level and (mon.nickname or "") == (src.nickname or "")
        and mon.personality == src.personality and Pokemon.isShiny(mon) == Pokemon.isShiny(src) and mon.otId == L.session().trainerId
        and mon.hp == mon.maxHp and mon.maxHp == src.maxHp and mon.moves[1] == src.moves[1] and mon.moves[4] == src.moves[4]
        and mon.pp[1] == mon.maxPp[1] and (mon.status or 0) == 0 and mon.ivs.spe == src.ivs.spe and mon.evs.spe == src.evs.spe,
        ("%s: MAX's #%d is the stolen %s L%d%s, healed (stolen: %s L%s)"):format(label, i, name(mon), mon.level,
          Pokemon.isShiny(mon) and " (shiny)" or "", src.species and name(src) or "nothing", tostring(src.level)))
    end
    local lead = st.enemy.mon
    L.check(st.enemy.partyIndex == 1 and lead.personality == stolen[1].personality and Pokemon.isShiny(lead) == Pokemon.isShiny(stolen[1]),
      label .. ": he leads with the Stolen Party's lead")
    L.check(st.tbdReclamation == nil, label .. ": the Reclamation's rules (refusals, the ace kept for last) are off for this trainer")
  end

  local function toMax(label, stops, wantStolen)
    L.check(at(TOWN, 18, 19) and ctx.var("VAR_MAP_SCENE_AZALEA_TOWN") == 0 and team(L.session().party) == "QUILAVA 18, PIDGEOTTO 18, MAREEP 16",
      label .. ": the start: outside AZALEA's POKeMON CENTER with QUILAVA, PIDGEOTTO and MAREEP")
    L.check(team(ctx.state().stolen.party) == (wantStolen or STOLEN), label .. ": the Theft took " .. team(ctx.state().stolen.party))
    shot(label .. "-start")
    if stops then
      -- the Rockets in town
      says(34, 6, 34, 7, GUARD, label .. ": the guard at the well turns the player away", label .. "-well-guard")
      L.step("up")
      L.check(at(TOWN, 34, 7), label .. ": the guard stands in the way of the well")
      says(9, 21, 9, 22, GYM_ROCKET, label .. ": the Rocket at the GYM door", label .. "-gym-rocket")
    end
    kurtLeaves(label)
    if stops then
      L.check(says(9, 6, 8, 6, { "Grandpa's gone…" }, label .. ": KURT's granddaughter is alone"), label .. ": the granddaughter's line")
    end
    door(4, 7, "down", TOWN)
    travel(34, 8)
    shot(label .. "-well-unguarded")
    L.check(people("ROCKET_M") == "9,21", label .. ": the guard has left the well, the GYM's Rocket stays (" .. people("ROCKET_M") .. ")")
    goldWarns(label)
    if stops then
      says(18, 16, 19, 16, KURT_FELL, label .. ": KURT, on his back in the well", label .. "-kurt-fell")
    end
    -- past the three grunts (each sees the player) to MAX
    heard = {}
    L.lines()
    travel(19, 13) -- below the first grunt, who looks south
    travel(17, 5)  -- in front of the second, who looks east
    travel(12, 4)  -- in front of the third
    travel(6, 5)
    keep()
    shot(label .. "-before-max")
    L.saidInOrder(heard, GRUNTS, label .. ": the three grunts' challenges and defeats on the way")
    local beaten = 0
    for i = 1, 3 do
      if Flags.isTrainerDefeated(Space.store, C.trainers["TRAINER_ROCKET_GRUNT_SLOWPOKE_WELL_" .. i]) then beaten = beaten + 1 end
    end
    L.check(beaten == 3, label .. ": all three grunts were fought and beaten (" .. beaten .. ")")
    L.check(people("EXECUTIVE_MAX") == "5,5" and people("SLOWPOKE") == "4,4 4,6", label .. ": MAX between two SLOWPOKE (" .. people("SLOWPOKE") .. ")")
    for _, mon in ipairs(L.session().party) do mon.hp = mon.maxHp end -- as after a visit to the POKeMON CENTER
    L.face("left")
    L.lines()
    L.tap("a")
    L.untilText("great KANTO CHAMPION")
    shot(label .. "-max-speaks")
    L.check(Objects.at(5, 5).facing == "right", label .. ": MAX faces the player")
    L.check(song() == C.songs.MUS_ENCOUNTER_ROCKET, ("%s: Team Rocket's encounter music plays (%s)"):format(label, tostring(song())))
    L.untilText("Remember your CHARIZARD?")
    shot(label .. "-max-names-the-lead")
    L.through(function() return Battle.isActive() end, "a", 3000, true)
    L.saidInOrder(L.lines(), MAX_INTRO, label .. ": MAX's speech, naming the Stolen Party's lead")
  end

  -- L.toCommand, but a level-up that offers a move is turned down (a player with four moves is asked
  -- "Delete a move?" and then "Stop learning?"; answering B to both asks for ever).
  -- Everything said is kept in `heard`. False when the battle has ended.
  local function nextCommand()
    local lastTap, question = 0, nil
    for f = 1, 12000 do
      for _, line in ipairs(L.lines()) do
        heard[#heard + 1] = line
        if line:find("Delete a move", 1, true) then question = "b" end
        if line:find("Stop learning", 1, true) then question = "a" end
      end
      if L.atCommand() then L.wait(10) return true end
      if not Battle.isActive() and f > 600 then return false end
      if Ui.choiceActive and Ui.choiceActive() then
        if f - lastTap >= 16 then lastTap = f; L.tap(question or "b") end
      elseif Ui.dialogPending and Ui.dialogPending() and f - lastTap >= 14 then
        lastTap = f
        L.tap("a")
      elseif Battle.isActive() and f - lastTap >= 90 then
        lastTap = f
        L.tap("a")
      else
        L.wait(1)
      end
    end
    return L.check(false, "battle reached a command menu")
  end

  -- After the well is cleared, however it went.
  local function cleared(label)
    L.check(ctx.var("VAR_MAP_SCENE_AZALEA_TOWN") == 3 and ctx.flag("FLAG_HIDE_SLOWPOKE_WELL_ROCKETS") and ctx.flag("FLAG_HIDE_SLOWPOKE_WELL_KURT")
      and ctx.flag("FLAG_HIDE_SLOWPOKE_WELL_GOLD") and ctx.flag("FLAG_HIDE_AZALEA_TOWN_WELL_GUARD") and ctx.flag("FLAG_HIDE_AZALEA_TOWN_ROCKETS")
      and not ctx.flag("FLAG_HIDE_KURTS_HOUSE_KURT") and not ctx.flag("FLAG_HIDE_KURTS_HOUSE_SLOWPOKE"),
      label .. ": the well is cleared (VAR_MAP_SCENE_AZALEA_TOWN 3; Rockets, KURT and GOLD gone from the well; KURT and SLOWPOKE at home)")
    L.check(Flags.isTrainerDefeated(Space.store, C.trainers.TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL), label .. ": MAX counts as battled")
    local lapras = ctx.state().stolen.party[2] -- by species: the win phase renamed this one NESSIE
    L.check(ctx.flag("FLAG_LOCKOUT_ACTIVE") and #ctx.state().stolen.party == 6 and Pokemon.name(lapras.species) == "LAPRAS" and lapras.level == 70,
      label .. ": the Lockout goes on, the Stolen Party is still stolen")
  end
  local function townWithoutRockets(label)
    L.check(at(TOWN) and people("ROCKET_M") == "", label .. ": no Rocket left in AZALEA TOWN (" .. people("ROCKET_M") .. ")")
    travel(9, 22)
    shot(label .. "-gym-door-free")
    door(9, 21, "up", GYM)
    shot(label .. "-in-the-gym")
    travel(Player.cellX, Player.cellY) -- settle
    L.step("down")
    if not at(TOWN) then L.step("down") end
    L.settle()
    L.check(at(TOWN), label .. ": back out of the GYM: " .. L.where())
  end
  local function kurtThanks(label, first)
    door(8, 8, "up", HOUSE)
    L.check(people("OLD_MAN_1") == "3,3" and people("SLOWPOKE") == "10,6", label .. ": KURT is home and the SLOWPOKE is back (" .. people() .. ")")
    local balls = Bag.get(L.session().bag, ctx.item("NET_BALL")) or 0
    if first then
      says(3, 3, 3, 4, KURT_THANKS, label .. ": KURT's thanks, the NET BALL, his advice", label .. "-kurt-thanks")
      L.check(Bag.get(L.session().bag, ctx.item("NET_BALL")) == balls + 1 and ctx.flag("FLAG_GOT_BALL_FROM_KURT"), label .. ": one NET BALL in the bag")
      shot(label .. "-after-kurt")
      balls = balls + 1
    end
    speakTo(3, 3, 3, 4)
    talk()
    local lines = L.lines()
    L.check(L.said(lines, "KURT: That BALL works best on") and not L.said(lines, "old craftsman's thanks")
      and Bag.get(L.session().bag, ctx.item("NET_BALL")) == balls, label .. ": asked again, KURT only chats (no second BALL)")
    says(9, 6, 8, 6, { "The SLOWPOKE my dad gave me came back! Its TAIL is growing back too!" }, label .. ": the granddaughter is happy",
      first and (label .. "-granddaughter") or nil)
    says(10, 6, 10, 7, { "SLOWPOKE: … Yawn?" }, label .. ": the SLOWPOKE at KURT's")
    door(4, 7, "down", TOWN)
  end
  local function wellEmpty(label)
    door(34, 6, "up", WELL)
    L.wait(40)
    L.check(quiet() and at(WELL, 20, 19), label .. ": down the well again, nothing starts")
    shot(label .. "-well-entrance-empty")
    L.check(people("ROCKET_M") == "" and people("ROCKET_F") == "" and people("EXECUTIVE_MAX") == "" and people("OLD_MAN_1") == "" and people("GOLD") == "",
      label .. ": no Rockets, no MAX, no KURT, no GOLD in the well (" .. people() .. ")")
    travel(6, 5)
    shot(label .. "-max-gone")
    L.check(people("SLOWPOKE") == "4,4 4,6", label .. ": the two SLOWPOKE are still there")
    says(4, 4, 5, 4, { "A SLOWPOKE with its TAIL cut off…" }, label .. ": a SLOWPOKE in the well")
    door(20, 18, "down", TOWN)
  end

  ------------------------------------------------------------------ lose
  local function lose()
    if not L.startScenario("azaleatown") then return end
    start()
    toMax("lose", true)
    local st = maxOpens("lose")
    if not st then return end
    isStolenParty(st, "lose")
    -- Every refusal roll is forced: at the well nobody refuses (theft.c, StolenMonRefusesMax).
    L.tbd().forceRefusal = true
    L.tbd().lastRefusal = nil
    local money, turns, switched, first, sawWin = L.session().money, 0, 0, true, false
    local lastTap = 0
    for f = 1, 30000 do
      if f % 4 == 0 then keep() end
      if not Battle.isActive() and f > 600 then break end
      if not sawWin and logSays("Pathetic") then sawWin = true; L.wait(40); shot("lose-max-win-text") end
      if PartyMenu.isOpen() then
        if f - lastTap >= 24 then
          lastTap = f
          local bst = Battle.getState()
          local mon = ((bst and bst.playerParty) or L.session().party)[PartyMenu.cursor]
          if mon and mon.hp > 0 then
            if switched == 0 then shot("lose-next-pokemon") end
            switched = switched + 1
            L.tap("a")
          else
            L.tap("down")
          end
        end
        L.wait(1)
      elseif L.atCommand() then
        L.wait(10)
        if first then first = false; shot("lose-max-battle-command") end
        turns = turns + 1
        L.useMove(1)
      elseif Ui.choiceActive and Ui.choiceActive() then
        if f - lastTap >= 16 then lastTap = f; L.tap("b") end
        L.wait(1)
      elseif Ui.dialogPending and Ui.dialogPending() and f - lastTap >= 14 then
        lastTap = f
        L.tap("a")
      elseif Battle.isActive() and f - lastTap >= 90 then
        lastTap = f
        L.tap("a")
      else
        L.wait(1)
      end
    end
    L.tbd().forceRefusal = nil
    keep()
    L.note("the battle took " .. turns .. " turns")
    L.check(L.said(heard, "Foe BLAZE used"), "lose: the stolen lead fights under its nickname (Foe BLAZE used ...)")
    L.check(L.tbd().lastRefusal == nil and not L.said(heard, "looked over") and not L.said(heard, "hesitated") and not L.said(heard, "ignored"),
      "lose: with every refusal roll forced, none of the Stolen Party refuses at the well")
    L.check(L.said(heard, "Pathetic. Your old team doesn't even hold back for you."), "lose: MAX's line on winning, in the battle")
    L.check(not L.said(heard, "whited out") and not L.said(heard, "is out of usable") and not L.said(heard, "paid"),
      "lose: no white-out text and no prize money asked for")
    local battleLines = #heard
    -- back in the well: MAX mocks, the screen goes dark, the player wakes in the POKeMON CENTER
    L.untilText("This is the team that")
    shot("lose-max-mocks")
    L.check(at(WELL, 6, 5), "lose: the battle ends in the well, not in a white-out: " .. L.where())
    L.check(L.session().party[1].hp == L.session().party[1].maxHp, "lose: the party was healed right after the battle (RIVAL_BATTLE_HEAL_AFTER)")
    L.untilText("Oh, you're awake!")
    shot("lose-wake-up")
    keep()
    L.check(at(CENTER, 7, 4) and Player.facing == "up", ("lose: the player wakes at the counter of AZALEA's POKeMON CENTER, facing the nurse (%s %s)"):format(L.where(), tostring(Player.facing)))
    L.check(people("NURSE") == "7,2", "lose: the nurse is behind the counter (" .. people("NURSE") .. ")")
    talk()
    keep()
    local after = {}
    for i = battleLines, #heard do after[#after + 1] = heard[i] end
    L.saidInOrder(after, MAX_MOCKS, "lose: MAX's mockery")
    L.saidInOrder(after, WAKE_UP, "lose: the nurse's words")
    shot("lose-awake")
    L.check(L.session().money == money, ("lose: losing costs nothing (money %d -> %d)"):format(money, L.session().money))
    local healed = true
    for _, mon in ipairs(L.session().party) do healed = healed and mon.hp == mon.maxHp and (mon.status or 0) == 0 end
    L.check(healed and #L.session().party == 3, "lose: the party is whole and healed")
    cleared("lose")
    L.check(L.session().healMap == CENTER, "lose: the POKeMON CENTER is where a white-out leads now")
    -- the scene does not play twice
    door(7, 7, "down", TOWN)
    shot("lose-town-after")
    door(18, 19, "up", CENTER)
    L.wait(40)
    L.check(quiet() and not Message.isOpen(), "lose: entering the POKeMON CENTER again starts nothing")
    door(7, 7, "down", TOWN)
    townWithoutRockets("lose")
    kurtThanks("lose", true)
    wellEmpty("lose")
    -- leave the town and come back
    travel(18, 19)
    L.saveGame()
    shot("lose-saved")
  end

  local function continued(label)
    if not L.boot("continue") then return end
    start()
    shot(label .. "-continued")
    L.check(at(TOWN, 18, 19), label .. ": continued outside the POKeMON CENTER: " .. L.where())
    cleared(label)
    L.check(ctx.flag("FLAG_GOT_BALL_FROM_KURT") and (Bag.get(L.session().bag, ctx.item("NET_BALL")) or 0) == 1, label .. ": KURT's NET BALL is in the bag")
    door(18, 19, "up", CENTER)
    L.wait(40)
    L.check(quiet() and not Message.isOpen(), label .. ": no wake-up scene in the POKeMON CENTER")
    door(7, 7, "down", TOWN)
    townWithoutRockets(label)
    kurtThanks(label, false)
    wellEmpty(label)
  end

  ------------------------------------------------------------------ win
  local function win()
    if not L.startScenario("azaleatown") then return end
    start()
    -- As if the player's LAPRAS had been a shiny one called NESSIE when it was stolen.
    local sess, lapras = L.session(), ctx.state().stolen.party[2]
    lapras.personality = bit.bxor(sess.trainerId, Pokemon.playerSecretId(sess))
    lapras.nickname = "NESSIE"
    L.check(Pokemon.isShiny(lapras), "win: the stolen LAPRAS is now a shiny one called NESSIE")
    toMax("win", false, "BLAZE 74, NESSIE 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66")
    local st = maxOpens("win")
    if not st then return end
    isStolenParty(st, "win")
    local money, sawShiny = sess.money, false
    heard = {}
    for turn = 1, 80 do
      if not nextCommand() then break end
      if turn == 1 then shot("win-max-battle-command") end
      if L.foeName() == "NESSIE" and not sawShiny then
        sawShiny = true
        shot("win-shiny-nessie")
        L.check(Pokemon.isShiny(Battle.getState().enemy.mon), "win: NESSIE comes out second, shiny, under her nickname")
      end
      L.foeToOneHp()
      L.healPlayer()
      L.useMove(1)
    end
    L.check(sawShiny, "win: MAX's second Pokemon was NESSIE")
    L.untilText("Tch. Lucky.")
    shot("win-max-retreats")
    keep()
    L.check(L.said(heard, "What?! That's not possible!"), "win: MAX's line on losing")
    L.check(at(WELL, 6, 5) and people("EXECUTIVE_MAX") == "5,5", "win: back in the well, MAX still there while he speaks")
    talk()
    keep()
    L.saidInOrder(heard, MAX_RETREATS, "win: MAX's retreat")
    shot("win-well-cleared")
    L.check(at(WELL, 6, 5) and people("EXECUTIVE_MAX") == "" and people("ROCKET_M") == "" and people("ROCKET_F") == "" and people("OLD_MAN_1") == ""
      and people("SLOWPOKE") == "4,4 4,6", "win: MAX, the grunts and KURT are gone, the SLOWPOKE stay (" .. people() .. ")")
    L.check(sess.money > money, ("win: prize money (%d -> %d)"):format(money, sess.money))
    L.check(song() ~= C.songs.MUS_ENCOUNTER_ROCKET, "win: the well's own music is back (" .. tostring(song()) .. ")")
    cleared("win")
    door(20, 18, "down", TOWN)
    shot("win-town-after")
    door(18, 19, "up", CENTER)
    L.wait(40)
    shot("win-center-no-scene")
    L.check(quiet() and not Message.isOpen() and ctx.var("VAR_MAP_SCENE_AZALEA_TOWN") == 3, "win: no wake-up scene in the POKeMON CENTER")
    door(7, 7, "down", TOWN)
    townWithoutRockets("win")
    kurtThanks("win", true)
    wellEmpty("win")
    travel(18, 19)
    L.saveGame()
  end

  if phase == "lose" then lose()
  elseif phase == "win" then win()
  else continued(phase) end
  L.finish()
end
