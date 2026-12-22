-- scene: elms-lab
-- Elm's lab from the Theft to the Gym journey, as game plays it
-- (data/maps/NewBarkTown_ElmsLab, NewBarkTown, Route30_MrPokemonsHouse, CherrygroveCity).
-- Starts: the scenario start `elmslab` (exports.startElmsLab: the state the Theft's
-- script leaves; the lab is entered by that script's own warp target). Everything
-- after it is progression: every map is reached on foot.
--   starters: three new games. TOTODILE from above the table (NO first, lose to
--             Gold), CHIKORITA from the right (win), CYNDAQUIL from below
--             (nickname typed, win). Waking, Elm, the closed west exit, the START
--             menu before and after, Elm's gifts, Gold, the errand. SAVE.
--   errand:   CONTINUE. The lab as saved; Silver at the window; a white-out (forced
--             by the driver on Route 29) and Elm's healing; on foot along
--             Route 29, Cherrygrove and Route 30 to Mr. Pokemon; the EGG, the
--             rest, Elm's call. SAVE in his house.
--   breakin:  CONTINUE. Back on foot; Silver's ambush (won; scene_silver_cherrygrove
--             has the rest); the officer, the name, the EGG handed over, the Gym
--             advice. SAVE in the lab.
--   after:    CONTINUE. The lab as saved: nobody left but Elm, no scene plays again.
-- Not covered: Elm's approach to a player left of the table at (7, 4); wild
-- battles (switched off for the walks; `basics` has one).
-- Run: tools/native.py run scene_elms_lab     Look: tools/native.py sheet .tbd/native/scene_elms_lab
-- phases: starters errand breakin after
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_elms_lab-" .. phase)
  local Player = require("src.core.game3.player")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local Battle = require("src.core.game3.battle")
  local Objects = require("src.core.game3.objects")
  local Pokemon = require("src.core.game3.pokemon")
  local Bag = require("src.core.game3.bag")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Encounters = require("src.core.game3.encounters")
  local StartMenu = require("src.ui.game3.start_menu")
  local SaveMenu = require("src.ui.game3.save_menu")
  local Naming = require("src.ui.game3.naming")
  local Audio = require("src.core.game3.audio")
  local ctx, C

  local LAB = "FR_NEW_BARK_TOWN_ELMS_LAB"
  local prefix = ({ starters = 1, errand = 2, breakin = 3, after = 4 })[phase]
  local shots = 0
  os.execute(('rm -f "%s"/%d[0-9][0-9]-*.png "%s"/stuck*.png'):format(os.getenv("POKEPORT_SHOT_DIR"), prefix, os.getenv("POKEPORT_SHOT_DIR")))
  local function shot(name)
    shots = shots + 1
    L.shot(("%d%02d-%s.png"):format(prefix, shots, name))
  end
  local function sess() return L.session() end
  local function quiet() return not L.event() and not L.busy() end
  local function var(name) return ctx.var(name) end
  local function flag(name) return ctx.flag(name) end
  local function scene() return var("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB") end
  local function monName(mon) return (mon.nickname and mon.nickname ~= "" and mon.nickname) or Pokemon.name(mon.species) end
  local function party()
    local out = {}
    for i, mon in ipairs(sess().party) do out[i] = monName(mon) .. " " .. mon.level end
    return table.concat(out, ", ")
  end
  local function count(item) return Bag.get(sess().bag, C.items["ITEM_" .. item]) end
  -- Who is on the map: "localId@x,y facing" of every visible object.
  local function object(localId)
    for _, o in ipairs(Objects.list and Objects.list() or Objects.objects or {}) do
      if o.localId == localId and not o.hidden then return o end
    end
  end

  -- A through a scene with a picture of each page of text (`brief`: of the first
  -- page under each label only). Returns the lines. `midway`: stop as soon as stop() is true.
  local brief, pictured = false, {}
  local function play(label, answer, stop, midway)
    L.throughPages(stop or quiet, answer, function()
      if brief and pictured[label] then return end
      pictured[label] = true
      shot(label)
    end, 9000, midway)
    return L.lines()
  end
  -- The needles were said, in this order (a sentence may run over two boxes).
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
  local function talk(direction, label, answer)
    L.face(direction)
    L.wait(6)
    L.tap("a")
    L.wait(6)
    return play(label, answer)
  end
  local function hidden(name) return flag("FLAG_HIDE_ELMS_LAB_" .. name) end
  local function at(localId)
    local o = Objects._byId[localId]
    if not o or o.hidden or not o.visible then return "gone" end
    return ("%d,%d %s"):format(o.cellX, o.cellY, tostring(o.facing))
  end
  local function menuRows(picture)
    L.tap("start")
    for _ = 1, 60 do if StartMenu.isOpen() then break end L.wait(1) end
    L.wait(12)
    local labels = {}
    for i, entry in ipairs(StartMenu.ENTRIES) do labels[i] = tostring(entry.label) end
    if picture then shot(picture) end
    L.tap("b")
    for _ = 1, 60 do if not StartMenu.isOpen() then break end L.wait(1) end
    L.wait(10)
    return table.concat(labels, ", ")
  end
  local function save(picture)
    L.tap("start")
    for _ = 1, 60 do if StartMenu.isOpen() then break end L.wait(1) end
    local row
    for i, entry in ipairs(StartMenu.ENTRIES) do if entry.id == "save" then row = i end end
    if not L.check(row ~= nil, "the START menu has SAVE") then return end
    for _ = 1, 12 do
      if StartMenu.cursor == row then break end
      L.tap(StartMenu.cursor < row and "down" or "up")
      L.wait(4)
    end
    L.tap("a")
    for _ = 1, 120 do if SaveMenu.isOpen() then break end L.wait(1) end
    L.wait(20)
    for _ = 1, 6 do
      if SaveMenu._phase == "saved" or not SaveMenu.isOpen() then break end
      L.tap("a")
      L.wait(30)
    end
    L.check(SaveMenu._phase == "saved", "the game was saved: " .. tostring(SaveMenu._phase) .. " " .. tostring(SaveMenu._error))
    if picture then shot(picture) end
    for _ = 1, 10 do
      if quiet() and not SaveMenu.isOpen() and not StartMenu.isOpen() then break end
      L.tap("a")
      L.wait(30)
    end
    L.check(quiet(), "back on the field after saving")
  end
  -- The naming screen: type `name` (capital letters) and confirm.
  local LETTERS = { A = { 1, 1 }, B = { 1, 2 }, C = { 1, 3 }, D = { 1, 4 }, E = { 1, 5 }, F = { 1, 6 },
    G = { 2, 1 }, H = { 2, 2 }, I = { 2, 3 }, J = { 2, 4 }, K = { 2, 5 }, L = { 2, 6 },
    M = { 3, 1 }, N = { 3, 2 }, O = { 3, 3 }, P = { 3, 4 }, Q = { 3, 5 }, R = { 3, 6 }, S = { 3, 7 },
    T = { 4, 1 }, U = { 4, 2 }, V = { 4, 3 }, W = { 4, 4 }, X = { 4, 5 }, Y = { 4, 6 }, Z = { 4, 7 } }
  local function typeName(name, picture)
    for _ = 1, 600 do if Naming.isOpen() and Naming._state and not L.busy() then break end L.wait(1) end
    L.wait(40)
    local st = Naming._state
    if not L.check(st ~= nil, "the naming screen opened") then return end
    for ch in name:gmatch(".") do
      local row, col = LETTERS[ch][1], LETTERS[ch][2]
      for _ = 1, 8 do if st.row == row then break end L.tap("down") L.wait(2) end
      for _ = 1, 12 do if st.col == col then break end L.tap(st.col < col and "right" or "left") L.wait(2) end
      L.tap("a")
      L.wait(3)
    end
    L.wait(10)
    shot(picture)
    L.check(st.name == name, "typed " .. name .. ": " .. tostring(st.name))
    L.tap("start")
    L.wait(3)
    L.tap("a")
    for _ = 1, 600 do if not Naming.isOpen() then break end L.wait(1) end
  end
  -- A trainer battle, from its start to the field. "win": the first move every
  -- turn (a hurt Pokemon is topped up, so the result does not hang on the dice);
  -- "lose": the second move, which does no damage, until the party is down.
  local BattleUi = require("src.core.game3.battle.ui")
  local function fight(how, label)
    for _ = 1, 1200 do if Battle.isActive() then break end L.wait(1) end
    if not L.check(Battle.isActive(), label .. ": the battle began") then return {} end
    for _ = 1, 900 do if BattleUi.dialogPending and BattleUi.dialogPending() then break end L.wait(1) end
    L.wait(30)
    shot(label .. "-battle-opens")
    local turns, topped = 0, 0
    while L.toCommand() do
      turns = turns + 1
      local st = L.battle()
      if turns == 1 then
        shot(label .. "-battle-command")
        L.note(("%s: %s (%s Lv%d, %d HP) against the player's %s Lv%d, %d HP"):format(label, tostring(st.enemy.trainerName or st.trainerName),
          L.foeName(), st.enemy.mon.level, st.enemy.mon.hp, monName(st.player.mon), st.player.mon.level, st.player.mon.hp))
      end
      if how == "win" then
        if st.player.mon.hp <= 11 then -- a critical hit takes 10
          st.player.mon.hp = st.player.mon.maxHp
          topped = topped + 1
        end
        L.useMove(1)
      else
        L.useMove(2)
      end
      if turns > 60 then L.check(false, label .. ": the battle ended within 60 turns") break end
    end
    L.note(("%s: %d turns, topped up %d times"):format(label, turns, topped))
    return L.lines()
  end

  ------------------------------------------------------------------ starters

  local BALL = { -- the ball's local id and flag, the species, Gold's pick (the one that beats it), his trainer, where Gold stands
    CYNDAQUIL = { id = 2, n = 0, x = 8, gold = "TOTODILE", trainer = "TRAINER_GOLD_ELMS_LAB_TOTODILE", silver = "CHIKORITA" },
    TOTODILE = { id = 3, n = 1, x = 9, gold = "CHIKORITA", trainer = "TRAINER_GOLD_ELMS_LAB_CHIKORITA", silver = "CYNDAQUIL" },
    CHIKORITA = { id = 4, n = 2, x = 10, gold = "CYNDAQUIL", trainer = "TRAINER_GOLD_ELMS_LAB_CYNDAQUIL", silver = "TOTODILE" },
  }

  -- Waking up: the Theft's warp and the lab's first script.
  local function wake(tag)
    L.tbd().startElmsLab()
    L.wait(30)
    L.check(sess().map == LAB and Player.cellX == 6 and Player.cellY == 4, tag .. "the Theft's warp: " .. L.where())
    L.check(#sess().party == 0 and not flag("FLAG_SYS_POKEMON_GET") and flag("FLAG_LOCKOUT_ACTIVE"),
      tag .. "no Pokemon, the Lockout on: [" .. party() .. "]")
    local lines = play("waking")
    inOrder(lines, { "came to on a cot in an unfamiliar laboratory.", "ELM: Oh! You're awake! Easy, now.", "A fisherman found you washed up",
      "I am PROF. ELM. This is NEW BARK TOWN, in the JOHTO region.", "PROF. OAK called ahead to say his CHAMPION was on the way.",
      "TEAM ROCKET took the ship? And every one of your POKéMON?", "I thought they had recently disbanded",
      "Rest a moment. Then come and talk to me. A TRAINER should not be", "without a POKéMON." }, tag .. "waking in the lab, Elm's welcome")
    L.check(scene() == 1, tag .. "lab scene 1 after waking: " .. scene())
    L.check(sess().healMap == LAB, tag .. "a white-out now leads to the lab (setrespawn): " .. tostring(sess().healMap))
    L.check(Player.facing == "up" and at(1) == "6,3 down", tag .. "the player faces Elm: Elm at " .. at(1))
  end

  -- One starter: from the tile `from` facing `toward`, NO first when `refuse`,
  -- a nickname when `nickname`, then Elm's gifts, Gold and the battle.
  local function choose(species, from, toward, o)
    local ball, tag = BALL[species], species .. ": "
    local gold = BALL[ball.gold]
    if o.refuse then
      L.goTo(o.refuse[1], o.refuse[2])
      L.face(o.refuse[3])
      L.wait(6)
      L.tap("a")
      L.untilText(o.refuse[5])
      L.wait(10)
      shot("asks-" .. o.refuse[4]:lower())
      L.check(Choice.isOpen(), tag .. "Elm asks about " .. o.refuse[4] .. " first, with YES/NO")
      L.check(at(1):find("right") ~= nil, tag .. "Elm has turned to the table: " .. at(1))
      play("declined", "b")
      L.check(#sess().party == 0 and scene() == 1 and not hidden(o.refuse[4] .. "_BALL") and at(BALL[o.refuse[4]].id) ~= "gone",
        tag .. "NO: nothing received, " .. o.refuse[4] .. "'s ball stays on the table")
      shot("after-no")
    end
    L.goTo(from[1], from[2])
    L.face(toward)
    L.wait(6)
    L.tap("a")
    local lines = play("asks-" .. species:lower(), "a", function() return Message.isOpen() and tostring(Message.currentPage() or ""):find("received the", 1, true) ~= nil end, true)
    for _ = 1, 200 do if not Message.isTyping() then break end L.wait(1) end
    shot("received-" .. species:lower())
    L.check(flag("FLAG_SYS_POKEMON_GET") and party() == species .. " 5", tag .. "received at Lv5, FLAG_SYS_POKEMON_GET set: [" .. party() .. "]")
    L.check(at(ball.id) == "gone" and hidden(species .. "_BALL"), tag .. "its ball left the table")
    -- the fanfare, then the nickname question
    L.through(function() return Choice.isOpen() end, "a", 2000, true)
    L.wait(10)
    shot("nickname-question")
    for _, line in ipairs(L.lines()) do lines[#lines + 1] = line end
    if o.nickname then
      L.tap("a")
      typeName(o.nickname, "naming-screen")
      L.check(sess().party[1].nickname == o.nickname, tag .. "the nickname is " .. tostring(sess().party[1].nickname))
    else
      L.tap("b")
    end
    for _ = 1, 200 do if not Choice.isOpen() and not (Message.isOpen() and tostring(Message.currentPage() or ""):find("nickname", 1, true)) then break end L.wait(1) end
    -- Elm comes over with the gifts
    for _, line in ipairs(play("elm-gifts", "a", function() return at(5) ~= "gone" end, true)) do lines[#lines + 1] = line end
    inOrder(lines, { o.question, "LOUIE received the " .. species, "from PROF. ELM!", "nickname",
      "ELM: A CHAMPION starting over at Level 5. I am sorry it came to this.", "Take these as well. It is not much,",
      "POKé BALL", "POTION" }, tag .. "Elm's question, the gift, the nickname question, the POKé BALLS and the POTION")
    L.check(count("POKE_BALL") == 5 and count("POTION") == 1, ("%s5 POKé BALLS and 1 POTION: %d, %d"):format(tag, count("POKE_BALL"), count("POTION")))
    L.check(var("VAR_JOHTO_STARTER") == ball.n and scene() == 2, ("%sVAR_JOHTO_STARTER %d, lab scene %d"):format(tag, var("VAR_JOHTO_STARTER"), scene()))
    -- Gold
    shot("gold-comes-in")
    lines = play("gold", "a", function() return Battle.isActive() end, true)
    inOrder(lines, { "GOLD: PROF. ELM! I'm here! Today's the day, right? My first POKéMON!", "You're the one they found on the beach!",
      "ELM says you're the CHAMPION of KANTO. For real?", "And you're starting over with one of these? Then so am I!",
      "GOLD: I'll take this one!", "GOLD received the " .. ball.gold, "from PROF. ELM!",
      "GOLD: Hey, LOUIE! We both just got our POKéMON.", "battle a CHAMPION on even terms again? Let's go!" }, tag .. "Gold's entrance, his pick and his challenge")
    L.check(at(1) == "6,3 down", tag .. "Elm is back at his place: " .. at(1))
    L.check(at(5):find(("%d,5"):format(gold.x), 1, true) ~= nil, ("%sGold stands below %s's place at %d,5: %s"):format(tag, ball.gold, gold.x, at(5)))
    L.check(at(gold.id) == "gone" and hidden(ball.gold .. "_BALL"), tag .. "Gold took " .. ball.gold .. "'s ball")
    local money, exp = sess().money, sess().party[1].exp
    lines = fight(o.battle, "gold")
    L.check(L.said(lines, "GOLD"), tag .. "the battle names GOLD")
    if o.battle == "win" then
      L.check(L.said(lines, "Aw, man! So that's a CHAMPION"), tag .. "Gold's words on losing")
      L.check(sess().money > money and sess().party[1].exp > exp, ("%sprize money and experience: %d to %d"):format(tag, money, sess().money))
    else
      L.check(L.said(lines, "I won? I beat the CHAMPION?!"), tag .. "Gold's words on winning")
      L.check(sess().money == money, ("%sa loss to Gold costs no money: %d to %d"):format(tag, money, sess().money))
    end
    for _, line in ipairs(lines) do if line:find("GOLD") or line:find("LOUIE") then L.note("battle text: " .. line:gsub("\n", " / ")) end end
    lines = join(lines, play("after-battle"))
    L.check(sess().map == LAB, tag .. "still in the lab after the battle (no white-out): " .. L.where())
    L.check(sess().party[1].hp == sess().party[1].maxHp or o.battle == "win", tag .. "after the loss the party is healed: " .. sess().party[1].hp .. "/" .. sess().party[1].maxHp)
    inOrder(lines, { "GOLD: That was the best! My heart is still pounding!", "I'm going to get stronger, and next time it'll be even better.",
      "I've got to show Mom, and then I'm off! See you out there, LOUIE!", "ELM: Ha ha! That boy has been counting the days.",
      "LOUIE, may I ask a favor while you find your feet?", "called MR. POKéMON, says he has made a discovery. He always does.",
      "I can't leave the lab, and you could use the practice.", "His house is on ROUTE 30, north of CHERRYGROVE CITY. Head west on ROUTE 29 to get there.",
      "And if you hear anything of TEAM ROCKET on the road, tell me.", "If your POKéMON are hurt, come back here and I will see to them." },
      tag .. "Gold's goodbye and Elm's errand")
    L.check(scene() == 3 and at(5) == "gone" and hidden("GOLD") and flag("FLAG_HIDE_GOLD_AT_HOME"), tag .. "lab scene 3, Gold gone (also from his house): scene " .. scene() .. ", Gold " .. at(5))
    L.check(Flags.isTrainerDefeated(Space.store, C.trainers[ball.trainer]) == true, tag .. ball.trainer .. " is marked fought")
    L.check(not hidden(ball.silver .. "_BALL") and at(BALL[ball.silver].id) ~= "gone", tag .. "the third ball (" .. ball.silver .. ") is still on the table")
    shot("errand-given")
  end

  if phase == "starters" then
    if not L.boot("new") then return L.finish() end
    ctx = L.tbd().ctx
    C = ctx.C

    -- 1. TOTODILE, with everything a player can try before choosing.
    wake("")
    shot("awake")
    L.note("START menu without a Pokemon: " .. menuRows("start-menu-no-pokemon"))
    local lines = talk("up", "elm-choose")
    inOrder(lines, { "ELM: Those three POKéMON on the table were raised here in the lab.", "you need one more than anyone.", "Go on. Choose one." }, "Elm before the choice")
    -- out of the door and to the west exit, which is closed without a Pokemon
    L.goTo(6, 12)
    L.step("down")
    L.settle()
    L.check(sess().map == "FR_NEW_BARK_TOWN", "the lab's door leads to New Bark Town: " .. L.where())
    shot("new-bark-town")
    L.goTo(2, 8)
    L.step("left")
    L.untilText("Wild POKéMON live in the tall grass")
    shot("west-exit-closed")
    lines = play("west-exit")
    inOrder(lines, { "Wild POKéMON live in the tall grass on ROUTE 29.", "Without a POKéMON of your own, it is too dangerous. PROF. ELM's offer is waiting at the LAB." },
      "the west exit is closed without a Pokemon")
    L.check(sess().map == "FR_NEW_BARK_TOWN" and Player.cellX == 2 and Player.cellY == 8, "the player is walked back east: " .. L.where())
    shot("walked-back")
    L.goTo(6, 8)
    L.step("up")
    L.settle()
    L.check(sess().map == LAB and Player.cellY == 12, "back in the lab by its door: " .. L.where())
    L.check(scene() == 1 and not L.event(), "the waking scene does not play twice")
    shot("lab-from-the-door")
    choose("TOTODILE", { 9, 3 }, "down", { refuse = { 8, 3, "down", "CYNDAQUIL", "You'll take CYNDAQUIL" },
      question = "ELM: Do you want TOTODILE, the WATER POKéMON?", battle = "lose" })
    L.note("START menu with a Pokemon: " .. menuRows("start-menu-with-pokemon"))

    -- 2. CHIKORITA from the right of the table.
    brief = true
    for _, run in ipairs({
      { "CHIKORITA", { 11, 4 }, "left", { question = "ELM: So, you like CHIKORITA, the GRASS POKéMON?", battle = "win" } },
      { "CYNDAQUIL", { 8, 5 }, "up", { question = "ELM: You'll take CYNDAQUIL, the FIRE POKéMON?", battle = "win", nickname = "EMBER" } },
    }) do
      pictured = {}
      L.tbd().freshGame()
      for _ = 1, 4000 do if game.phase == "field" then break end L.wait(1) end
      L.wait(30)
      wake(run[1] .. ": ")
      choose(unpack(run))
    end

    -- 3. What stays: Elm's reminder, the last ball, the menu; then SAVE.
    L.goTo(6, 4)
    lines = talk("up", "elm-reminder")
    inOrder(lines, { "ELM: MR. POKéMON's house is on ROUTE 30, north of CHERRYGROVE CITY. Take ROUTE 29 west.",
      "If your POKéMON are hurt, come back here and I will see to them." }, "Elm's reminder of the errand")
    L.goTo(10, 5)
    lines = talk("up", "last-ball")
    inOrder(lines, { "It contains a POKéMON raised by PROF. ELM." }, "the last ball cannot be taken")
    L.check(#sess().party == 1, "one Pokemon in the party")
    local rows = menuRows("start-menu-saved-run")
    L.check(rows:find("POKéMON", 1, true) ~= nil, "the START menu has POKéMON: " .. rows)
    save("saved")
    return L.finish()
  end

  ------------------------------------------------------------------ on foot

  local Collision = require("src.core.game3.collision")
  local MapNamePopup = require("src.ui.game3.map_name_popup")
  local function song() local c = Audio.currentSong and Audio.currentSong() return tonumber(type(c) == "table" and c.id or c) end
  local function plays(name, label) L.check(song() == C.songs[name], ("%s plays %s: song %s"):format(label, name, tostring(song()))) end
  -- After a door or a map's edge: wait for the game, and for the old map's border to fade from view.
  local function arrive(map, x, y, label)
    L.settle()
    local popup = MapNamePopup.isActive() and tostring(MapNamePopup._name) or nil
    L.wait(50)
    L.check(sess().map == map and (not x or (Player.cellX == x and Player.cellY == y)), ("%s: at %s"):format(label, L.where()))
    return popup
  end
  -- Walk to x,y; a trainer on the way is fought (and beaten), text is read.
  local function travel(x, y, label)
    for _ = 1, 12 do
      local how = L.goTo(x, y)
      if how == "there" or how == "map" or how == nil then return how end
      if Battle.isActive() or require("src.core.game3.battle_transition").isActive() then
        fight("win", "trainer")
      end
      local lines = play(label or "on-the-way")
      for _, line in ipairs(lines) do L.note("on the way: " .. line:gsub("\n", " / ")) end
    end
  end
  if phase == "errand" then
    if not L.boot("continue") then return L.finish() end
    ctx = L.tbd().ctx
    C = ctx.C
    L.tbd().DayNight.override = 12
    Encounters.onStep = function() return nil end -- no wild Pokemon on the walks
    L.wait(40)
    shot("continued")
    -- the lab as it was saved
    L.check(sess().map == LAB and Player.cellX == 10 and Player.cellY == 5, "CONTINUE: in the lab where the game was saved: " .. L.where())
    L.check(scene() == 3 and party():find("^EMBER %d$") and var("VAR_JOHTO_STARTER") == 0, ("the save kept scene %d, [%s]"):format(scene(), party()))
    L.check(at(1) == "6,3 down" and at(2) == "gone" and at(3) == "gone" and at(4) ~= "gone" and at(5) == "gone" and at(6) == "gone",
      ("the lab after loading: Elm %s, balls %s / %s / %s, Gold %s, officer %s"):format(at(1), at(2), at(3), at(4), at(5), at(6)))
    L.check(not L.event(), "no scene starts by itself")
    plays("MUS_ELMS_LAB", "the lab")
    L.goTo(6, 4)
    inOrder(talk("up", "elm-reminder"), { "ELM: MR. POKéMON's house is on ROUTE 30" }, "Elm still reminds of the errand")

    -- out of the lab; Silver at the window
    L.goTo(6, 12)
    L.step("down")
    local popup = arrive("FR_NEW_BARK_TOWN", 6, 8, "out of the lab's door")
    L.check(popup == "NEW BARK TOWN", "the map name shows: " .. tostring(popup))
    plays("MUS_NEW_BARK_TOWN", "New Bark Town")
    shot("new-bark-town")
    L.check(at(3) == "2,6 right", "Silver stands at the lab's window: " .. at(3))
    local beside
    for _, spot in ipairs({ { 3, 6, "left" }, { 2, 7, "up" }, { 1, 6, "right" } }) do
      if L.goTo(spot[1], spot[2], true) == "there" then beside = spot break end
    end
    if not L.check(beside ~= nil, "a tile next to Silver can be reached") then return L.finish() end
    local lines = talk(beside[3], "silver-at-the-window")
    inOrder(lines, { "… … …", "So this is the famous ELM POKéMON LAB…", "…What are you staring at?" }, "Silver at the window")
    L.check(at(3) == "2,6 right", "Silver turns back to the window: " .. at(3))
    shot("silver-turned-back")

    -- west along Route 29 (the exit is open now)
    L.goTo(0, 8)
    L.check(not L.event(), "with a Pokemon nobody stops the player at the west exit")
    L.step("left")
    popup = arrive("FR_ROUTE_29", 59, 12, "west of New Bark Town")
    L.check(popup == "ROUTE 29", "the map name shows: " .. tostring(popup))
    plays("MUS_ROUTE29", "Route 29")
    shot("route-29-east")
    -- A white-out before the first Pokemon Center: Elm heals the party
    -- (field_screen_effect.c, EventScript_AfterWhiteOutElmHeal). The driver faints the
    -- party and calls the engine's white-out, as a lost wild battle does.
    do
      local Rush = require("src.ui.game3.whiteout_rush")
      sess().party[1].hp = 0
      require("src.core.game3.field").respawnAtHeal()
      for _ = 1, 1500 do if Rush.isActive() and Rush.phase() == "wait" then break end L.wait(1) end
      L.wait(10)
      shot("white-out")
      local text = tostring(Rush.text()):gsub("%s+", " ")
      L.check(text:find("LOUIE scurried back to PROF. ELM's LAB, protecting the exhausted and fainted POKéMON from further harm", 1, true) ~= nil,
        "the white-out text is the lab's: " .. text)
      L.tap("a")
      lines = play("elm-heals", "a", function() return not Rush.isActive() and quiet() end)
      inOrder(lines, { "ELM: LOUIE! You look exhausted. Let me see to your POKéMON.", "ELM: There, all better.",
        "Wild POKéMON are no joke when you are starting from scratch. Keep a POTION or two on hand." }, "after a white-out Elm heals the party")
      L.check(sess().map == LAB and Player.cellX == 6 and Player.cellY == 4 and Player.facing == "up", "the white-out leads to the tile in front of Elm: " .. L.where())
      L.check(sess().party[1].hp == sess().party[1].maxHp and scene() == 3, "the party is healed, the lab's scene unchanged")
      plays("MUS_ELMS_LAB", "the lab after the white-out")
      L.goTo(6, 12)
      L.step("down")
      arrive("FR_NEW_BARK_TOWN", 6, 8, "out of the lab again")
      L.goTo(0, 8)
      L.step("left")
      arrive("FR_ROUTE_29", 59, 12, "on Route 29 again")
    end
    travel(30, 11)
    shot("route-29-middle")
    travel(0, 10)
    L.step("left")
    popup = arrive("FR_CHERRYGROVE_CITY", 41, 14, "west of Route 29")
    L.check(popup == "CHERRYGROVE CITY", "the map name shows: " .. tostring(popup))
    plays("MUS_CHERRYGROVE_CITY", "Cherrygrove City")
    shot("cherrygrove-east")
    L.goTo(38, 14)
    L.check(not L.event() and at(5) == "gone", "on the way out nobody waits at Cherrygrove's east end (Silver " .. at(5) .. ")")
    -- north to Route 30
    local north
    for x = 8, 33 do
      if Collision.canEnter(game, x, 0, { fromX = x, fromY = 1, dir = "up", elevation = Player.currentElevation }) and L.goTo(x, 0, true) == "there" then north = x break end
    end
    L.check(north ~= nil, "a way north out of Cherrygrove: x " .. tostring(north))
    shot("cherrygrove-north")
    L.step("up")
    popup = arrive("FR_ROUTE_30", north - 8, 55, "north of Cherrygrove")
    L.check(popup == "ROUTE 30", "the map name shows: " .. tostring(popup))
    plays("MUS_ROUTE30", "Route 30")
    shot("route-30-south")
    travel(18, 8)
    L.check(Player.cellX == 18 and Player.cellY == 8, "below Mr. Pokemon's door: " .. L.where())
    shot("mr-pokemons-house")
    sess().party[1].hp = 3 -- to see him heal it
    L.step("up")

    -- the errand
    lines = play("errand", "a", function() return scene() == 4 end)
    inOrder(lines, { "Hello, hello! You must be the one PROF. ELM said he would send.", "I am MR. POKéMON. I love rare and curious things.",
      "This is what I want PROF. ELM to examine.", "LOUIE received the MYSTERY EGG from MR. POKéMON!",
      "A couple who run a POKéMON DAY CARE gave me that EGG.", "I was intrigued, so I sent word to PROF. ELM. For POKéMON evolution, he is the authority.",
      "You have come a long way. Let your POKéMON rest a moment.", "There! Good as new.", "I am counting on you to get that EGG to PROF. ELM safely.",
      "Ring, ring…", "MR. POKéMON's phone is ringing. He holds it out. “It's for you.”", "ELM: H-hello? LOUIE? It's a disaster!",
      "Uh, um, it's just terrible! What should I do? It… Oh, no…", "Please get back here now!", "Click! The line went dead." }, "Mr. Pokemon, the EGG, the rest and Elm's call")
    L.check(sess().map == "FR_ROUTE_30_MR_POKEMONS_HOUSE" and Player.cellX == 4 and Player.cellY == 5, "the player was walked up to Mr. Pokemon: " .. L.where())
    L.check(flag("FLAG_GOT_MYSTERY_EGG"), "FLAG_GOT_MYSTERY_EGG is set")
    L.check(sess().party[1].hp == sess().party[1].maxHp, ("the party was healed: %d/%d"):format(sess().party[1].hp, sess().party[1].maxHp))
    L.check(scene() == 4 and var("VAR_MAP_SCENE_CHERRYGROVE_CITY") == 1, ("lab scene %d, Cherrygrove scene %d"):format(scene(), var("VAR_MAP_SCENE_CHERRYGROVE_CITY")))
    L.check(flag("FLAG_HIDE_NEW_BARK_TOWN_SILVER") and not hidden("OFFICER") and hidden("CHIKORITA_BALL"),
      "Silver left the window, the officer is in the lab, CHIKORITA's ball is gone")
    plays("MUS_CHERRYGROVE_CITY", "Mr. Pokemon's house")
    shot("after-the-call")
    inOrder(talk("up", "mr-pokemon-after"), { "PROF. ELM sounded upset.", "You had better hurry back to NEW BARK TOWN." }, "Mr. Pokemon afterwards")
    save("saved-at-mr-pokemons")
    return L.finish()
  end

  if phase == "breakin" then
    if not L.boot("continue") then return L.finish() end
    ctx = L.tbd().ctx
    C = ctx.C
    L.tbd().DayNight.override = 12
    Encounters.onStep = function() return nil end
    L.wait(40)
    shot("continued")
    L.check(sess().map == "FR_ROUTE_30_MR_POKEMONS_HOUSE" and scene() == 4 and flag("FLAG_GOT_MYSTERY_EGG") and not L.event(),
      "CONTINUE in Mr. Pokemon's house: scene " .. scene() .. ", the errand does not play again")
    L.goTo(4, 8)
    L.step("down")
    arrive("FR_ROUTE_30", 18, 8, "out of Mr. Pokemon's door")
    shot("route-30-outside")
    -- south to Cherrygrove
    local south
    for x = 0, 25 do
      if Collision.canEnter(game, x, 55, { fromX = x, fromY = 54, dir = "down", elevation = Player.currentElevation }) then
        local how = travel(x, 55)
        if how == "there" then south = x break end
      end
    end
    L.check(south ~= nil, "a way south out of Route 30: x " .. tostring(south))
    L.step("down")
    arrive("FR_CHERRYGROVE_CITY", south + 8, 0, "south of Route 30")
    shot("cherrygrove-from-the-north")
    L.check(at(5) == "gone", "Silver is not to be seen in Cherrygrove before the ambush: " .. at(5))

    -- Silver's ambush (the bottom row; scene_silver_cherrygrove has every case)
    local how = L.goTo(38, 15)
    L.check(how == "event" and Player.cellX == 38 and Player.cellY == 15, "stepping on the lane's end starts the ambush: " .. tostring(how) .. " at " .. L.where())
    local lines = play("silver", "a", function() return Battle.isActive() end, true)
    inOrder(lines, { "… … …", "You got a POKéMON at the LAB.", "What a waste. A wimp like you.", "Don't you get what I'm saying?",
      "Well, I too have a good POKéMON. I'll show you what I mean!" }, "Silver before the battle")
    L.check(at(5) == "39,15 left", "Silver stands in front of the player: " .. at(5))
    lines = fight("win", "silver")
    L.check(L.said(lines, "???") and L.said(lines, "CHIKORITA"), "the battle is against ??? with CHIKORITA")
    L.check(L.said(lines, "Humph. Are you happy you won?"), "Silver's words on losing")
    lines = join(lines, play("silver-after"))
    inOrder(lines, { "You want to know who I am?", "I'm going to be the world's greatest POKéMON TRAINER.", "Something fell from his pocket. It's a TRAINER CARD.",
      "The name on it reads SILVER.", "Give that back! That's mine!", "…You saw my name, didn't you." }, "Silver after the battle")
    L.check(var("VAR_MAP_SCENE_CHERRYGROVE_CITY") == 2 and at(5) == "gone" and flag("FLAG_HIDE_CHERRYGROVE_CITY_SILVER"), "Cherrygrove scene 2, Silver gone: " .. at(5))
    for i = 1, 20 do L.wait(30) if song() == C.songs.MUS_CHERRYGROVE_CITY then L.note("the town's song is back after " .. i * 30 .. " frames") break end end -- fadedefaultbgm
    plays("MUS_CHERRYGROVE_CITY", "Cherrygrove after the ambush")
    shot("silver-gone")

    -- east along Route 29 to New Bark Town
    L.goTo(41, 15)
    L.step("right")
    arrive("FR_ROUTE_29", 0, 11, "east of Cherrygrove")
    travel(59, 12)
    L.step("right")
    arrive("FR_NEW_BARK_TOWN", 0, 8, "east of Route 29")
    L.check(at(3) == "gone", "Silver no longer stands at the lab's window: " .. at(3))
    shot("new-bark-window-empty")
    L.goTo(6, 8)
    L.step("up")

    -- the break-in
    lines = play("breakin", "a", function() return scene() == 5 end)
    inOrder(lines, { "ELM: LOUIE! It's terrible!", "While my back was turned, someone broke the window and took the last of the POKéMON from the table!",
      "OFFICER: I was told a POKéMON was stolen here, and I've just begun my search for clues.", "Rule number one: the criminal always returns to the scene.",
      "Oh my. So you're the one!", "ELM: No, no! LOUIE was away on an errand for me.",
      "If anything, LOUIE knows better than any of us what it is to have POKéMON stolen.", "OFFICER: I see. My apologies.",
      "A red-haired boy was seen running west. You came from that way.", "You battled him? Did you happen to get his name?",
      "LOUIE told the OFFICER the name on the boy's TRAINER CARD: SILVER.", "OFFICER: SILVER. Got it.", "Thank you for your help with the investigation!",
      "ELM: What a day. First you wash ashore, and now this.", "But tell me. What was MR. POKéMON's great discovery?",
      "LOUIE handed the MYSTERY EGG to PROF. ELM.", "ELM: An EGG! I will need time to study this properly.",
      "LOUIE, a thief here, and TEAM ROCKET at sea. JOHTO is not as quiet as I believed.",
      "If you mean to find the people who took your POKéMON, you will need to be strong again first.",
      "Take the POKéMON GYM challenge. The GYM LEADERS hear everything that happens in their towns.",
      "The nearest GYM is in VIOLET CITY, north of ROUTE 30 and ROUTE 31." }, "the break-in: Elm, the officer, the name, the EGG, the Gym advice")
    L.check(sess().map == LAB and Player.cellX == 6 and Player.cellY == 4 and Player.facing == "up", "the player was walked up to Elm: " .. L.where() .. " " .. tostring(Player.facing))
    L.check(scene() == 5 and not flag("FLAG_GOT_MYSTERY_EGG") and at(6) == "gone" and hidden("OFFICER"), "lab scene 5, the EGG handed over, the officer gone: " .. at(6))
    L.check(at(2) == "gone" and at(3) == "gone" and at(4) == "gone", "the table is empty")
    plays("MUS_ELMS_LAB", "the lab")
    shot("after-the-breakin")
    inOrder(talk("up", "elm-gym-advice"), { "ELM: A thief here, and TEAM ROCKET at sea.", "The nearest GYM is in VIOLET CITY, north of ROUTE 30 and ROUTE 31." }, "Elm's Gym advice again")
    save("saved-in-the-lab")
    return L.finish()
  end

  if phase == "after" then
    if not L.boot("continue") then return L.finish() end
    ctx = L.tbd().ctx
    C = ctx.C
    L.wait(40)
    shot("continued")
    L.check(sess().map == LAB and scene() == 5 and not L.event(), "CONTINUE in the lab: scene " .. scene() .. ", nothing plays again")
    L.check(at(1) == "6,3 down" and at(2) == "gone" and at(3) == "gone" and at(4) == "gone" and at(5) == "gone" and at(6) == "gone",
      ("the lab after loading: Elm %s, balls %s / %s / %s, Gold %s, officer %s"):format(at(1), at(2), at(3), at(4), at(5), at(6)))
    L.check(party() == "EMBER 6" or party():find("EMBER", 1, true) ~= nil, "the party: [" .. party() .. "]")
    inOrder(talk("up", "elm-gym-advice"), { "ELM: A thief here, and TEAM ROCKET at sea." }, "Elm's Gym advice after loading")
    -- out and in again: still nothing
    L.goTo(6, 12)
    L.step("down")
    arrive("FR_NEW_BARK_TOWN", 6, 8, "out of the lab")
    L.step("up")
    arrive(LAB, 6, 12, "into the lab again")
    L.check(not L.event() and scene() == 5, "coming back in starts no scene")
    shot("lab-again")
    -- What Elm says later in the journey (NewBarkTown_ElmsLab_EventScript_ElmGymAdvice):
    -- the badges and the League are set by the driver, this is not progression.
    L.goTo(6, 4)
    ctx.setFlag("FLAG_JOHTO_BADGE01_GET", true)
    inOrder(talk("up", "elm-keep-going"), { "ELM: How is the GYM challenge going,", "Come and see me when you have all eight JOHTO BADGES." },
      "after the first badge Elm no longer gives directions to VIOLET CITY")
    ctx.setFlag("FLAG_JOHTO_BADGE08_GET", true)
    local balls = count("MASTER_BALL")
    inOrder(talk("up", "elm-master-ball"), { "ELM: Hi, LOUIE! Thanks to you,", "MASTER BALL", "The MASTER BALL is the best!",
      "I think you can make much better use of it than I can, LOUIE!", "ELM: All eight JOHTO BADGES?", "VICTORY ROAD lies beyond it." },
      "with eight badges Elm gives the MASTER BALL, then points to the League")
    L.check(count("MASTER_BALL") == balls + 1 and flag("FLAG_GOT_MASTER_BALL_FROM_ELM"), "the MASTER BALL is in the bag: " .. count("MASTER_BALL"))
    inOrder(talk("up", "elm-go-to-league"), { "ELM: All eight JOHTO BADGES?" }, "the MASTER BALL is given once")
    L.check(count("MASTER_BALL") == balls + 1, "still one MASTER BALL: " .. count("MASTER_BALL"))
    ctx.setFlag("FLAG_BEAT_JOHTO_LEAGUE", true)
    inOrder(talk("up", "elm-champion"), { "ELM: The JOHTO LEAGUE's new CHAMPION!", "I'm so proud of you, LOUIE." }, "Elm after the Johto League")
    return L.finish()
  end
  L.finish()
end
