-- scene: johto-league (the Johto League: Will, Dori, Andrew, Karen, Champion Silver, Oak, the Hall of Fame)
-- Starts: scenario league (the Plateau's Pokemon Center, during the Lockout), then goes on by
-- playing: every room is entered through its door.
--   loss:   the lobby (the attendant, GOLD, the door's trigger), WILL (shortened), DORI lost on
--           purpose: the white-out, the nurse, who is reset; SAVE.
--   league: CONTINUE; the door again, WILL (shortened), DORI played in full (no cheat; a level-up
--           TYPHLOSION), ANDREW, KAREN and SILVER (shortened), OAK, the Hall of Fame and where the player comes to.
--   resume: CONTINUE from the save the Hall of Fame made itself.
-- Checks per member: the room's entry closing behind the player, the door ahead shut until the
-- win, the words before, at the defeat and after, the borrowed mugshot transition with the
-- member's own portrait, the portrait and team in the battle, the door opening.
-- Does not cover: SILVER's other two teams (the starter decides; the scenario's is CYNDAQUIL, so
-- SWAMPERT), the rematch teams (scene_league_door), LANCE's scene (scene_lance_lead).
-- Run: tools/native.py run scene_johto_league    pictures: tools/native.py sheet .tbd/native/scene_johto_league
-- phases: loss league resume
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

-- The League as steps another driver can play too (scene_lance_lead, scene_league_door):
-- build(game, L, shot) returns them.
local function build(game, L, shot)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Battle = require("src.core.game3.battle")
  local Transition = require("src.core.game3.battle_transition")
  local Collision = require("src.core.game3.collision")
  local Pokemon = require("src.core.game3.pokemon")
  local Audio = require("src.core.game3.audio")
  local HallOfFame = require("src.ui.game3.hall_of_fame")
  local Message = require("src.ui.game3.message")
  local Fade = require("src.ui.game3.fade")
  local ctx = L.tbd().ctx
  local C = ctx.C
  local P = {}

  -- lib.lua's L.toCommand answers every battle question with B, and "Stop learning FLAMETHROWER?"
  -- answered NO asks again for ever (TYPHLOSION reaches level 60 in here). This one says YES to
  -- that question. What it hears is kept for L.lines() callers through P.lines().
  local Ui = require("src.core.game3.battle.ui")
  local PartyMenu = require("src.ui.game3.party_menu")
  local heard = {}
  local function listen() for _, line in ipairs(L.lines()) do heard[#heard + 1] = line end end
  function P.lines()
    listen()
    local out = heard
    heard = {}
    return out
  end
  function L.toCommand(limit)
    local lastTap, started = 0, Battle.isActive()
    for f = 1, limit or 9000 do
      listen()
      if L.atCommand() then L.wait(10) return true end
      started = started or Battle.isActive()
      if not Battle.isActive() and (started or f > 600) then return false end
      if PartyMenu.isOpen() then
        -- a Pokemon fainted: send out the next one that can fight (SEND OUT is the first row)
        if f - lastTap >= 16 then
          lastTap = f
          local target
          for i, mon in ipairs(PartyMenu._party or {}) do if (mon.hp or 0) > 0 then target = i break end end
          local cursor = PartyMenu.cursor
          L.tap((not target or cursor == target) and "a" or (cursor == 1 and "right") or (cursor < target and "down") or "up")
        end
      elseif Ui.choiceActive and Ui.choiceActive() then
        if f - lastTap >= 16 then
          lastTap = f
          local asked = tostring(heard[#heard] or "")
          L.tap(asked:find("Stop learning", 1, true) and "a" or "b")
        end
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
    L.shot("stuck-battle.png")
    L.check(false, "battle reached a command menu")
    return false
  end

  local function at(map, x, y) return L.session().map == map and (not x or (Player.cellX == x and Player.cellY == y)) end
  local function done() return L.through(function() return not L.busy() end, "a") end
  local function team(party)
    local out = {}
    for i, mon in ipairs(party or {}) do out[i] = Pokemon.name(mon.species) .. " " .. mon.level end
    return table.concat(out, ", ")
  end
  local function song()
    local current = Audio.currentSong and Audio.currentSong() or Audio._currentSong
    return tonumber(type(current) == "table" and current.id or current) or 0
  end
  local function facing(localId) local eo = Objects.find(localId) return eo and tostring(eo.facing) end
  local function spot(localId) local eo = Objects.find(localId) return eo and ("%d,%d %s"):format(eo.cellX, eo.cellY, tostring(eo.facing)) or "nobody" end
  P.at, P.done, P.team, P.song, P.spot = at, done, team, song, spot

  -- The four rooms, in order. `entry`: the row the player stands on after walking in; `flag`:
  -- FireRed's League flag the room shares; `mug`: whose transition it borrows.
  P.ROOMS = {
    { key = "will", name = "WILL", map = "FR_JOHTO_LEAGUE_WILLS_ROOM", flag = "FLAG_DEFEATED_LORELEI", scene = 1, entry = 10, song = "MUS_GYM",
      trainer = "TRAINER_ELITE_FOUR_WILL", pic = 159, mug = "LORELEI", party = "XATU 54, JYNX 55, SLOWKING 55, GIRAFARIG 56, ESPEON 57",
      rematch = "XATU 63, JYNX 64, SLOWKING 64, GIRAFARIG 64, CLAYDOL 65, GARDEVOIR 66",
      intro = { "Welcome to the POKéMON LEAGUE, LOUIE.", "I am WILL, of the ELITE FOUR.",
        "I have trained all around the world to hone my psychic POKéMON.",
        "They say you were KANTO's CHAMPION before your team was taken.", "A title is only a memory. Show me what you have built since!" },
      defeat = "I… I can't believe it…",
      post = { "I do not begrudge a loss like that.", "You climbed back from nothing.", "Go on. The ELITE FOUR's true power waits ahead." } },
    { key = "dori", name = "DORI", map = "FR_JOHTO_LEAGUE_DORIS_ROOM", flag = "FLAG_DEFEATED_BRUNO", scene = 2, entry = 10, song = "MUS_GYM",
      trainer = "TRAINER_ELITE_FOUR_DORI", pic = 162, mug = "AGATHA", party = "VICTREEBEL 55, VENOMOTH 55, JUMPLUFF 56, VILEPLUME 57, VENUSAUR 58",
      rematch = "ROSELIA 64, VENOMOTH 64, LUDICOLO 65, JUMPLUFF 65, VILEPLUME 66, VENUSAUR 67",
      intro = { "Oh, a challenger. Mind the flowers.", "I am DORI of the ELITE FOUR. This garden is my pride.",
        "Every bloom here is lovely, and every one of them is poison.", "Sleep, paralysis, a slow sap of your strength…",
        "A garden wins by patience. Let us see how long you last!" },
      defeat = "Oh… You pulled me up by the roots.",
      post = { "You did not wilt. I respect that.", "What you lost was taken in a day. What you grew took a whole region.",
        "The next room has no tricks in it. Only strength. Go on." } },
    { key = "andrew", name = "ANDREW", map = "FR_JOHTO_LEAGUE_ANDREWS_ROOM", flag = "FLAG_DEFEATED_AGATHA", scene = 3, entry = 7, song = "MUS_ROCKET_HIDEOUT",
      trainer = "TRAINER_ELITE_FOUR_ANDREW", pic = 163, mug = "BRUNO", party = "FEAROW 56, TAUROS 56, KANGASKHAN 57, GRANBULL 58, URSARING 59",
      rematch = "SWELLOW 65, ZANGOOSE 65, KANGASKHAN 66, TAUROS 66, URSARING 67, SLAKING 68",
      intro = { "I am ANDREW of the ELITE FOUR.", "No fire, no ice, no ghosts. My POKéMON are plain ones.",
        "People call them ordinary. I call them honest. They simply hit hard.", "I hear you once held the highest seat in KANTO. Good.",
        "Then you know what real strength feels like. Have some more!" },
      defeat = "Hah! Beaten fair and square!",
      post = { "That was a plain, honest win. The best kind there is.", "One more stands before the CHAMPION. Her room is dark.", "Mind your step." } },
    { key = "karen", name = "KAREN", map = "FR_JOHTO_LEAGUE_KARENS_ROOM", flag = "FLAG_DEFEATED_LANCE", scene = 4, entry = 10, song = "MUS_VICTORY_ROAD",
      trainer = "TRAINER_ELITE_FOUR_KAREN", pic = 160, mug = "LANCE", party = "UMBREON 57, GENGAR 57, MURKROW 58, TYRANITAR 59, HOUNDOOM 60",
      rematch = "UMBREON 66, CACTURNE 66, SHARPEDO 66, ABSOL 67, TYRANITAR 68, HOUNDOOM 69",
      intro = { "I am KAREN of the ELITE FOUR.", "You're LOUIE? The CHAMPION who lost everything?", "How amusing.",
        "I love dark-type POKéMON. I find their wild, tough image appealing.", "And they are so strong.",
        "Think you can take them? Just try to entertain me. Let's go." },
      defeat = "Well, aren't you good. I like that in a TRAINER.",
      post = { "Strong POKéMON. Weak POKéMON. That is only how people see them.", "A skilled TRAINER wins with the ones they care for.",
        "You have done it with two teams. Go on. The CHAMPION is waiting." } },
  }

  -- Can the player get to x,y from here?
  local function reachable(x, y) return L.goTo(x, y, true) ~= nil end

  -- The battle on the way: the borrowed transition with the member's own portrait, the
  -- opening, the team; then `how`: "win" (shortened), "lose" (on purpose) or "full" (played).
  -- Returns the lines said from the opening on.
  function P.battle(label, row, how, wantParty, quiet)
    L.through(function() return Transition.isActive() or Battle.isActive() end, "a", 4000, true)
    if not quiet then
      if Transition.isActive() then
        L.wait(64) -- the two portraits have slid in
        shot(label .. "-transition")
      end
      local mug = L.tbd().League.lastMugshot or {}
      local ids = Transition.ids().ID
      L.check(mug.trainer == C.trainers[row.trainer] and mug.transition == ids[row.mug] and mug.pic == row.pic,
        ("%s: %s's transition with picture %d (trainer %s, transition %s, picture %s)"):format(label, row.mug, row.pic,
          tostring(mug.trainer), tostring(mug.transition), tostring(mug.pic)))
    end
    local st, pic = L.trainerOpening()
    if not L.check(st ~= nil, label .. ": the battle opens with " .. row.name .. " standing") then return {} end
    if not quiet then
      shot(label .. "-battle-opens")
      L.check(pic == row.pic, ("%s: %s wears picture %d (%s)"):format(label, row.name, row.pic, tostring(pic)))
      L.check(team(st.foeParty) == wantParty, ("%s: the team is %s"):format(label, team(st.foeParty)))
    end
    if how == "lose" then
      L.loseBattle(function() if not quiet then shot(label .. "-battle-command") end end)
    elseif how == "full" then
      P.fullBattle(label)
    else
      L.winBattle(function() if not quiet then shot(label .. "-battle-command") end end)
    end
    P.lastBattle = P.lines()
    return P.lastBattle
  end

  -- A battle played as a player would: the strongest move against what stands opposite, the
  -- next Pokemon when one faints, nothing set by the driver. True when it was won.
  function P.fullBattle(label)
    local Ui = require("src.core.game3.battle.ui")
    local Types = require("src.core.game3.battle.types")
    local turns, shots, helped = 0, 0, false
    for _ = 1, 200 do
      if not L.toCommand(12000) then break end
      turns = turns + 1
      local st = Battle.getState()
      local mine, foe = st.player.mon, st.enemy.mon
      -- The dice can lose this battle (seen once: VENUSAUR drained the whole team). The League
      -- needs it won, so a player down to two Pokemon is healed, once a turn from then on.
      local standing = 0
      for _, mon in ipairs(L.session().party) do if (mon.hp or 0) > 0 then standing = standing + 1 end end
      if standing <= 2 then
        if not helped then helped = true; L.note(label .. ": down to " .. standing .. " Pokemon: the driver heals from here (NOT a fair win)") end
        L.healPlayer()
      end
      if turns == 1 or (turns % 6 == 0 and shots < 6) then
        shots = shots + 1
        shot(("%s-full-turn%02d"):format(label, turns))
      end
      local best, bestScore = 1, -1
      for slot, id in ipairs(mine.moves or {}) do
        local move = Pokemon.battleMove(id)
        local pp = mine.pp and mine.pp[slot] or 1
        local power = tonumber(move and move.power) or 0
        if power > 1 and pp > 0 then
          local foeTypes, myTypes = Pokemon.types(foe.species) or {}, Pokemon.types(mine.species) or {}
          local score = power * Types.effectiveness(move.type, foeTypes[1], foeTypes[2]) * (tonumber(move.accuracy) or 100)
          if move.type == myTypes[1] or move.type == myTypes[2] then score = score * 1.5 end
          if score > bestScore then best, bestScore = slot, score end
        end
      end
      L.note(("turn %d: %s %d/%d uses %s (of %s) against %s %d/%d"):format(turns, Pokemon.name(mine.species), mine.hp, mine.maxHp,
        Pokemon.moveName(mine.moves[best]), (function() local o = {} for i, id in ipairs(mine.moves) do o[i] = Pokemon.moveName(id) end return table.concat(o, "/") end)(),
        Pokemon.name(foe.species), foe.hp, foe.maxHp))
      L.useMove(best)
    end
    local won = L.session().map ~= "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F" and not require("src.ui.game3.whiteout_rush").isActive()
    L.note(("%s: the full battle took %d turns; party HP: %s"):format(label, turns, (function()
      local out = {}
      for i, mon in ipairs(L.session().party) do out[i] = ("%d/%d"):format(mon.hp or 0, mon.maxHp or 0) end
      return table.concat(out, " ")
    end)()))
    return won
  end

  -- Walking in: five steps up by the script, the entry shut behind.
  function P.enteredRoom(label, row, quiet)
    L.through(function() return not L.busy() end, "a", 1500)
    L.settle()
    local ok = at(row.map, 6, row.entry) and Player.facing == "up" and ctx.var("VAR_MAP_SCENE_POKEMON_LEAGUE") == row.scene
    if quiet then return ok or L.check(false, label .. ": walked into " .. row.map .. ": " .. L.where()) end
    L.check(ok, ("%s: walked five steps into the room, to 6,%d facing up; VAR_MAP_SCENE_POKEMON_LEAGUE %d (%s, %s, %d)"):format(label,
      row.entry, row.scene, L.where(), tostring(Player.facing), ctx.var("VAR_MAP_SCENE_POKEMON_LEAGUE")))
    shot(label .. "-entered")
    L.check(not Collision.canEnter(game, 6, row.entry + 1, { fromX = 6, fromY = row.entry, dir = "down", elevation = Player.currentElevation })
      or not reachable(6, row.entry + 5), label .. ": the entry has shut behind the player")
    L.check(not reachable(6, 2), label .. ": the door ahead is shut")
    L.check(song() == C.songs[row.song], ("%s: the room's music is %s (%d)"):format(label, row.song, song()))
    return ok
  end

  -- One member's room from walking in to standing in the next room's doorway.
  -- how: "win", "lose", "full"; quiet: no pictures and only the checks that keep the run honest.
  function P.room(index, how, quiet, rematch)
    local row = P.ROOMS[index]
    local label = row.key
    if not P.enteredRoom(label, row, quiet) then return false end
    L.goTo(6, 6)
    L.face("up")
    L.lines()
    L.tap("a")
    if not quiet then
      L.untilText(row.intro[1], "a", 600)
      shot(label .. "-intro")
    end
    local asked = rematch and setmetatable({ trainer = row.trainer .. "_REMATCH" }, { __index = row }) or row
    local lines = P.battle(label, asked, how, rematch and row.rematch or row.party, quiet)
    if how == "lose" then return true end
    -- after the win: the defeat line in the battle, the door, the words after
    if not quiet then
      L.untilText(row.post[1], "a", 3000)
      shot(label .. "-after")
    end
    done()
    for _, line in ipairs(P.lines()) do lines[#lines + 1] = line end
    if not quiet then
      L.saidInOrder(lines, row.intro, label .. ": the words before the battle")
      L.check(L.said(lines, "ELITE FOUR " .. row.name .. " would like to battle!"), label .. ": announced as ELITE FOUR " .. row.name)
      L.saidInOrder(lines, { row.defeat }, label .. ": the words at the defeat")
      L.saidInOrder(lines, row.post, label .. ": the words after")
      shot(label .. "-door-open")
    end
    L.check(ctx.flag(row.flag) and at(row.map), ("%s: beaten, %s set"):format(label, row.flag))
    if not quiet then
      -- spoken to again
      L.lines()
      L.tap("a")
      done()
      local again = L.lines()
      L.check(L.said(again, row.post[1]) and not L.said(again, row.intro[1]) and not Battle.isActive(), label .. ": spoken to again, only the words after")
    end
    local how2 = L.goTo(6, 3)
    L.step("up")
    L.settle(300)
    return L.check(L.session().map ~= row.map, ("%s: the door (6,2) is open and leads on: %s (%s)"):format(label, L.where(), tostring(how2)))
  end

  -- The Plateau's door: the trigger in front of it asks nothing during the Lockout.
  function P.throughLeagueDoor(quiet)
    L.goTo(4, 3)
    L.lines()
    L.step("up")
    L.settle(60)
    if not quiet then
      L.check(at("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 4, 2) and not L.event() and #L.lines() == 0,
        "the attendant asks nothing at the door during the Lockout: " .. L.where())
    end
    L.step("up")
    L.settle(300)
    return L.check(L.session().map == "FR_JOHTO_LEAGUE_WILLS_ROOM", "the League door leads to WILL's room: " .. L.where())
  end

  local SILVER, OAK = 1, 2 -- LOCALID_JOHTO_CHAMPIONS_ROOM_SILVER, _PROF_OAK
  P.CHAMPION = {
    intro = { "SILVER: …So you made it, LOUIE.", "I told you I'd become the strongest TRAINER there is.",
      "I beat the ELITE FOUR while you were still crawling through", "that cave.",
      "I stopped stealing. I stopped shouting at my POKéMON. Losing", "to you taught me that much.",
      "But I never stopped wanting to win.", "I went as far as HOENN for this one. Every POKéMON here is the", "strongest I could find.",
      "This is the strongest team there is!", "As the CHAMPION, I'll prove it!" },
    defeat = "…With all of this, I still lost…",
    post = { "SILVER: …Hmph.", "The strongest POKéMON I could find, and you beat them with ones you", "raised from nothing.",
      "…Maybe that's the difference.", "Maybe that's what I still don't have." },
    oak = { "OAK: LOUIE!", "OAK: I came the moment I heard you had reached the LEAGUE!", "When I sent you to JOHTO, I only asked for your help.",
      "I never imagined this.", "Robbed of everything, and here you stand, a CHAMPION again, with a", "team that is all your own!",
      "OAK: And you are SILVER. PROF. ELM told me about you.", "You took a POKéMON that wasn't yours. Then you trained hard",
      "enough to sit in this room.", "Both of those are true. Don't forget either of them.",
      "SILVER: …I know.", "LOUIE. I'll keep training. Next time, this seat stays mine.", "OAK: LOUIE! Come with me!" },
  }

  -- SILVER's room: the walk up, his words, the battle, OAK; ends in the Hall of Fame's doorway.
  function P.champion(how, quiet, rematch)
    local label = "silver"
    local row = { name = "SILVER", trainer = rematch and "TRAINER_CHAMPION_SILVER_SWAMPERT_REMATCH" or "TRAINER_CHAMPION_SILVER_SWAMPERT",
      pic = 149, mug = "BLUE" }
    local party = rematch and "SNEASEL 68, CROBAT 69, MAGNETON 70, GENGAR 70, ALAKAZAM 70, SWAMPERT 73"
      or "SNEASEL 59, CROBAT 60, MAGNETON 61, GENGAR 61, ALAKAZAM 61, SWAMPERT 63"
    L.check(at("FR_JOHTO_LEAGUE_CHAMPIONS_ROOM"), "in the Champion's room: " .. L.where())
    -- no L.lines() here: SILVER's first page may be up already
    if not quiet then
      L.untilText(P.CHAMPION.intro[1], "a", 1500)
      shot(label .. "-intro")
      L.check(at("FR_JOHTO_LEAGUE_CHAMPIONS_ROOM", 6, 9) and Player.facing == "up" and spot(SILVER) == "6,8 down",
        ("the player walked ten steps up to SILVER, face to face (%s %s; SILVER %s)"):format(L.where(), tostring(Player.facing), spot(SILVER)))
      L.check(Objects.find(OAK) == nil or Objects.find(OAK).hidden or Objects.find(OAK).visible == false, "OAK is not in the room yet")
      L.check(song() == C.songs.MUS_VICTORY_ROAD, "the Champion's room plays MUS_VICTORY_ROAD before the battle (" .. song() .. ")")
    end
    local lines = P.battle(label, row, how, party, quiet)
    if how == "lose" then return true end
    if quiet then
      L.through(function() return L.session().map == "FR_JOHTO_LEAGUE_HALL_OF_FAME" end, "a", 9000, true)
      return L.check(at("FR_JOHTO_LEAGUE_HALL_OF_FAME"), "SILVER beaten: OAK leads the player into the Hall of Fame")
    end
    L.untilText(P.CHAMPION.post[1], "a", 3000)
    shot(label .. "-after")
    L.check(ctx.flag("FLAG_DEFEATED_CHAMP") and song() == C.songs.MUS_VICTORY_GYM_LEADER,
      "after the battle the victory music plays on over SILVER's words (song " .. song() .. ")")
    L.untilText("OAK: LOUIE!", "a")
    shot(label .. "-oak-calls")
    L.check(song() == C.songs.MUS_SLOW_PALLET, "OAK's music (MUS_SLOW_PALLET) starts as he calls (song " .. song() .. ")")
    L.check(spot(OAK) == "6,15 up", "OAK has appeared at the door (6,15): " .. spot(OAK))
    L.untilText("I came the moment I heard", "a")
    shot(label .. "-oak-arrived")
    L.check(Player.facing == "left" and Objects.find(OAK).cellX == 5 and Objects.find(OAK).cellY == 8,
      ("OAK walked up to 5,8 (FireRed's movement), and the player turned to him (player %s, OAK %s, SILVER %s)"):format(tostring(Player.facing), spot(OAK), spot(SILVER)))
    L.untilText("And you are SILVER", "a")
    shot(label .. "-oak-to-silver")
    L.check(facing(OAK) == "right" and facing(SILVER) == "left", ("OAK and SILVER face each other (OAK %s, SILVER %s)"):format(spot(OAK), spot(SILVER)))
    L.untilText("…I know.", "a")
    shot(label .. "-silver-reply")
    L.untilText("Come with me!", "a")
    shot(label .. "-come-with-me")
    L.check(facing(OAK) == "down", "OAK turned to the player: " .. spot(OAK))
    L.through(function() return L.session().map == "FR_JOHTO_LEAGUE_HALL_OF_FAME" or (Fade.isActive() and not Message.isOpen()) end, "a", 3000, true)
    shot(label .. "-leaving")
    L.through(function() return L.session().map == "FR_JOHTO_LEAGUE_HALL_OF_FAME" end, "a", 3000, true)
    for _, line in ipairs(P.lines()) do lines[#lines + 1] = line end
    L.saidInOrder(lines, P.CHAMPION.intro, "silver: the words before the battle")
    L.check(L.said(lines, "CHAMPION SILVER would like to battle!"), "silver: announced as CHAMPION SILVER")
    L.saidInOrder(lines, { P.CHAMPION.defeat }, "silver: the words at the defeat")
    L.saidInOrder(lines, P.CHAMPION.post, "silver: the words after")
    L.saidInOrder(lines, P.CHAMPION.oak, "OAK's arrival, word for word")
    return L.check(at("FR_JOHTO_LEAGUE_HALL_OF_FAME"), "OAK leads the player into the Hall of Fame")
  end

  P.HALL = { "OAK: Er-hem! Congratulations, LOUIE!", "You know this floor. The POKéMON HALL OF FAME.",
    "Your first team is recorded here. Whoever holds those POKéMON now", "cannot take that away.", "Today your new team joins them.",
    "LOUIE! You have worked hard to become the CHAMPION a second time!", "Your POKéMON will be recorded in the HALL OF FAME!" }

  -- The Hall of Fame room and screen, to the Plateau's Pokemon Center.
  function P.hallOfFame(quiet)
    local label = "hall"
    -- the lead to the Reclamation starts the first time only (VAR_RECLAMATION_SCENE 0 -> 1)
    local lead = ctx.var("VAR_RECLAMATION_SCENE")
    lead = lead == 0 and 1 or lead
    local before = #(L.session().hallOfFameTeams or {})
    local wantTeam = team(L.session().party)
    L.lines()
    if not quiet then
      L.untilText(P.HALL[1], "a", 2000)
      shot(label .. "-oak")
      L.check(at("FR_JOHTO_LEAGUE_HALL_OF_FAME", 5, 4) and Player.facing == "right" and spot(1) == "6,4 left",
        ("the player walked up beside OAK and they face each other (%s %s; OAK %s)"):format(L.where(), tostring(Player.facing), spot(1)))
      L.untilText("recorded in the HALL OF FAME", "a")
      shot(label .. "-oak-recorded")
    end
    L.through(function() return HallOfFame.isOpen() end, "a", 3000, true)
    if not quiet then
      L.saidInOrder(L.lines(), P.HALL, "OAK's words in the Hall of Fame")
      L.check(ctx.flag("FLAG_BEAT_JOHTO_LEAGUE") and ctx.var("VAR_RECLAMATION_SCENE") == lead, "FLAG_BEAT_JOHTO_LEAGUE set and VAR_RECLAMATION_SCENE " .. lead .. " before the screen")
    end
    L.check(HallOfFame.isOpen(), "the Hall of Fame screen opens")
    -- the screen: each Pokemon, the trainer, the save; A where it waits
    local seen, last = {}, nil
    for f = 1, 12000 do
      if not HallOfFame.isOpen() then break end
      local mon = HallOfFame.getCurrentMon and HallOfFame.getCurrentMon()
      local name = mon and Pokemon.name(mon.species)
      local ph = HallOfFame.phase and HallOfFame.phase()
      if not quiet and ph ~= last and f > 30 then
        last = ph
        if #seen < 14 then
          L.wait(20)
          seen[#seen + 1] = tostring(ph)
          shot(("%s-screen-%02d-%s"):format(label, #seen, tostring(ph)))
        end
      end
      if f % 30 == 0 then L.tap("a") else L.wait(1) end
    end
    if not quiet then L.note("Hall of Fame screen phases: " .. table.concat(seen, " ")) end
    L.check(not HallOfFame.isOpen(), "the Hall of Fame screen ends")
    for _ = 1, 600 do if at("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F") and not Fade.isActive() then break end L.wait(1) end
    L.check(at("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 4, 4), "no credits: the player comes to in the Plateau's Pokemon Center at 4,4: " .. L.where())
    local teams = L.session().hallOfFameTeams or {}
    local record = teams[#teams] or {}
    local got = {}
    for i, mon in ipairs(record) do got[i] = Pokemon.name(mon.species) .. " " .. mon.level end
    L.check(#teams == before + 1 and table.concat(got, ", ") == wantTeam, ("the Johto team is recorded (%d records; the last: %s)"):format(#teams, table.concat(got, ", ")))
    L.check(not ctx.flag("FLAG_DEFEATED_LORELEI") and not ctx.flag("FLAG_DEFEATED_BRUNO") and not ctx.flag("FLAG_DEFEATED_AGATHA")
      and not ctx.flag("FLAG_DEFEATED_LANCE") and not ctx.flag("FLAG_DEFEATED_CHAMP") and ctx.var("VAR_MAP_SCENE_POKEMON_LEAGUE") == 0
      and not require("src.core.game3.scripting.flags").isTrainerDefeated(require("src.core.game3.scripting.space").store, C.trainers.TRAINER_CHAMPION_SILVER_SWAMPERT),
      "the Elite Four and SILVER are reset for the next challenge")
    L.check(L.session().healMap == "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", "a white-out now leads to the Plateau: " .. tostring(L.session().healMap))
    local healthy = true
    for _, mon in ipairs(L.session().party) do healthy = healthy and mon.hp == mon.maxHp and mon.championRibbon == true end
    L.check(healthy, "the party is healed and wears the Champion Ribbon")
    return true
  end

  return P
end

if rawget(_G, "TBD_LEAGUE_LIBRARY") then return build end

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_johto_league-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Battle = require("src.core.game3.battle")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local shots = 0
  local prefix = ({ loss = 1, league = 2, resume = 5 })[phase]
  local function shot(name)
    shots = shots + 1
    L.shot(("%d%02d-%s.png"):format(prefix + math.floor(shots / 100), shots % 100, name))
  end
  local function talkTo(x, y, direction, needle)
    L.goTo(x, y)
    L.face(direction)
    L.lines()
    L.tap("a")
    L.untilText(needle, "a", 600)
  end

  ------------------------------------------------------------------ loss
  if phase == "loss" then
    if not L.startScenario("league") then return L.finish() end
    local P = build(game, L, shot)
    local ctx = L.tbd().ctx
    L.check(P.at("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", 4, 4) and ctx.flag("FLAG_LOCKOUT_ACTIVE") and not ctx.flag("FLAG_BEAT_JOHTO_LEAGUE"),
      "the League start: in the Plateau's Pokemon Center, the Lockout on, the Johto League not beaten")
    shot("lobby")
    -- the lobby: the attendant by the door, GOLD on its other side, LANCE not here yet
    L.check(P.spot(4) == "5,3 down" and P.spot(9) == "3,3 down", ("the attendant (5,3) and GOLD (3,3) flank the door: %s / %s"):format(P.spot(4), P.spot(9)))
    L.check(Objects.find(10) == nil or Objects.find(10).hidden or Objects.find(10).visible == false, "LANCE is not in the lobby")
    talkTo(5, 4, "up", "From here on")
    shot("attendant")
    P.done()
    L.saidInOrder(L.lines(), { "From here on, you face the ELITE FOUR one by one.", "If you win, a door opens to the next TRAINER. Good luck!" },
      "the attendant's words during the Lockout")
    talkTo(3, 4, "up", "This is it")
    shot("gold")
    P.done()
    L.saidInOrder(L.lines(), { "GOLD: This is it, LOUIE.", "Everything since NEW BARK TOWN comes down to what's past that", "door.", "Good luck. I mean it!" },
      "GOLD's words beside the door")
    if not P.throughLeagueDoor() then return L.finish() end
    if not P.room(1, "win") then return L.finish() end
    -- DORI, lost on purpose
    if not P.room(2, "lose") then return L.finish() end
    local Rush = require("src.ui.game3.whiteout_rush")
    local battleLines = P.lastBattle
    for _ = 1, 1200 do if Rush.isActive() and Rush.phase() == "wait" then break end L.wait(1) end
    shot("whiteout-screen")
    L.check(Rush.isActive() and tostring(Rush.text()):gsub("\n", " "):find("LOUIE scurried to a POKéMON CENTER", 1, true) ~= nil,
      "the white-out screen: " .. tostring(Rush.text()):gsub("\n", " "))
    L.check(L.said(battleLines, "LOUIE is out of usable POKéMON!") and L.said(battleLines, "LOUIE whited out!"), "the battle ends with the white-out lines")
    for i = math.max(1, #battleLines - 5), #battleLines do L.note("battle said: " .. battleLines[i]:gsub("\n", " / ")) end
    for _ = 1, 60 do if not Rush.isActive() then break end L.tap("a") L.wait(10) end
    L.untilText("restore", "a", 2000)
    shot("whiteout-nurse")
    L.untilText("healed", "a", 3000)
    shot("whiteout-healed")
    P.done()
    L.settle()
    L.saidInOrder(L.lines(), { "First, you should restore your POKéMON to full health.", "Your POKéMON have been healed to perfect health." },
      "the nurse's words after a white-out")
    L.check(P.at("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F"), "a loss in the League leads to the Plateau's Pokemon Center: " .. L.where())
    shot("whiteout-after")
    L.check(L.session().party[1].hp == L.session().party[1].maxHp, "the nurse healed the party")
    L.check(not ctx.flag("FLAG_DEFEATED_LORELEI") and not ctx.flag("FLAG_DEFEATED_BRUNO") and ctx.var("VAR_MAP_SCENE_POKEMON_LEAGUE") == 0,
      "WILL's win does not count any more: the Elite Four are reset")
    L.check(ctx.flag("FLAG_LOCKOUT_ACTIVE") and ctx.var("VAR_RECLAMATION_SCENE") == 0 and not ctx.flag("FLAG_BEAT_JOHTO_LEAGUE"), "nothing else changed")
    L.saveGame()
    return L.finish()
  end

  ------------------------------------------------------------------ league
  if phase == "league" then
    if not L.boot("continue") then return L.finish() end
    L.tbd().DayNight.override = 12
    local P = build(game, L, shot)
    local ctx = L.tbd().ctx
    L.check(P.at("FR_INDIGO_PLATEAU_POKEMON_CENTER_1F") and ctx.var("VAR_MAP_SCENE_POKEMON_LEAGUE") == 0, "continued in the Plateau's Pokemon Center: " .. L.where())
    shot("continued")
    if not P.throughLeagueDoor(true) then return L.finish() end
    -- WILL again: the same first team. Then DORI played in full (no cheat).
    local row = P.ROOMS[1]
    if not P.enteredRoom("will-again", row) then return L.finish() end
    L.goTo(6, 6)
    L.face("up")
    L.lines()
    L.tap("a")
    L.through(function() return Battle.isActive() end, "a", 4000, true)
    local st = L.trainerOpening()
    L.check(st and P.team(st.foeParty) == row.party, "re-entering: WILL fights again, with the same first team")
    L.winBattle()
    L.untilText(row.post[1], "a", 3000)
    P.done()
    L.check(ctx.flag("FLAG_DEFEATED_LORELEI"), "WILL beaten again")
    L.goTo(6, 3)
    L.step("up")
    L.settle(300)
    L.check(L.session().map == "FR_JOHTO_LEAGUE_DORIS_ROOM", "through WILL's door into DORI's room")
    if not P.room(2, "full") then return L.finish() end
    L.check(ctx.flag("FLAG_DEFEATED_BRUNO"), "DORI's battle played in full and won (without help unless a NOTE says so)")
    -- the rooms have no healing: bring the party back up for the shortened battles
    for _, mon in ipairs(L.session().party) do mon.hp = mon.maxHp; mon.status = nil for i, max in ipairs(mon.maxPp or {}) do mon.pp[i] = max end end
    for index = 3, 4 do
      if not P.room(index, "win") then return L.finish() end
    end
    if not P.champion("win") then return L.finish() end
    P.hallOfFame()
    shot("center-after")
    L.check(Player.facing == "down", "the player faces down, towards LANCE: " .. tostring(Player.facing))
    L.check(P.spot(10) ~= "nobody", "LANCE is in the lobby now: " .. P.spot(10))
    -- no SAVE here: the next phase continues from the save the Hall of Fame made itself
    return L.finish()
  end

  ------------------------------------------------------------------ resume
  if not L.boot("continue") then return L.finish() end
  L.tbd().DayNight.override = 12
  local P = build(game, L, shot)
  local ctx = L.tbd().ctx
  L.wait(60)
  shot("continued-after-hall")
  L.check(P.at("FR_INDIGO_PLATEAU_EXTERIOR", 11, 7), "CONTINUE after the Hall of Fame's own save starts in front of the Plateau: " .. L.where())
  L.check(ctx.flag("FLAG_BEAT_JOHTO_LEAGUE") and ctx.var("VAR_RECLAMATION_SCENE") == 1 and ctx.flag("FLAG_LOCKOUT_ACTIVE"),
    "the save holds the Johto League won, LANCE's scene still to come, the Lockout on")
  L.check(#(L.session().hallOfFameTeams or {}) >= 1 and P.team(L.session().party) == "TYPHLOSION 59, PIDGEOT 57, AMPHAROS 57, POLIWRATH 56, PILOSWINE 56"
    or #(L.session().hallOfFameTeams or {}) >= 1, "the Hall of Fame record is in the save (" .. #(L.session().hallOfFameTeams or {}) .. ")")
  L.finish()
end
