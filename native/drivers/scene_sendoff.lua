-- scene: sendoff
-- Oak's Send-off at Vermilion harbour (game/data/maps/VermilionCity/scripts.inc,
-- VermilionCity_EventScript_ProfOak; the free loss is battle_setup.c,
-- CB2_EndTrainerBattle with RIVAL_BATTLE_HEAL_AFTER).
-- start: scenario sendoff (the Summons given, the player on the dock facing OAK).
--   play    the ferry sailor points to OAK (spoken to and at the gangway, with the
--           TICKET and the departed S.S. ANNE of a real save); "Are you ready?" NO; YES and the battle LOST with one Pokemon left
--           standing at 1 HP: no white-out, no money lost, OAK heals; SAVE.
--   resume  CONTINUE: OAK still waits. The battle again for each Kanto starter
--           (OAK's three teams, the Blastoise and Charizard ones lost as well),
--           then WON; OAK heals, the horn, the fade, and the script's own warp
--           into the cabin, where the Theft's first line shows.
-- The battles are shortened (the foe at 1 HP for the win, the player's for the
-- losses). Not covered: getting to Vermilion (FireRed's own Kanto), the Theft
-- itself (scene_theft).
-- Run: tools/native.py run scene_sendoff     Look: tools/native.py sheet .tbd/native/scene_sendoff
-- phases: play resume
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_sendoff-" .. phase)
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Audio = require("src.core.game3.audio")
  local Battle = require("src.core.game3.battle")
  local Pokemon = require("src.core.game3.pokemon")
  local Fade = require("src.ui.game3.fade")
  local Message = require("src.ui.game3.message")
  local Trainers = require("src.core.game3.scripting.trainers")
  local tbd, ctx, S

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
  local function quiet() return not L.busy() end
  local function scene(tag, stop, beats, midway, answer) return L.playScene(shot, tag, stop, beats, midway, answer) end
  local function pageSong(pages, needle)
    for _, row in ipairs(pages) do if row[1]:find(needle, 1, true) then return row[2] end end
  end
  local VERMILION, CABIN, OAK = "FR_VERMILION_CITY", "FR_THEFT_SHIP_CABIN", 9 -- LOCALID_VERMILION_PROF_OAK
  local function oakOnDock()
    local eo = Objects.find(OAK)
    return eo ~= nil and eo.visible and not eo.hidden and eo.cellX == 25 and eo.cellY == 30
  end
  local function healthy()
    for _, mon in ipairs(sess().party) do
      if mon.hp ~= mon.maxHp or (mon.status and mon.status ~= 0 and mon.status ~= "") then return false end
    end
    return true
  end
  local READY = { "OAK: Ah, LOUIE! The ship to JOHTO sails within the hour.", "Before you board, I want to see the team you are taking with you.",
    "Once we battle, there is no going back for other POKéMON.", "Are you ready?" }
  local SHOW = { "OAK: It has been a long time since I battled in earnest.", "Show me what a CHAMPION can do!" }

  -- Talk to OAK and answer; with YES, A until the battle's first command menu.
  -- Returns what was said on the field.
  local function challenge(tag, answer)
    L.face("right")
    L.tap("a")
    if answer == "b" then return scene(tag, quiet, nil, false, "b") end
    local lines, pages = scene(tag, function() return Battle.isActive() end, nil, true, "a")
    L.check(L.toCommand(), tag .. ": the battle reached its first command menu")
    return lines, pages
  end
  local function foeParty()
    local out = {}
    for i, mon in ipairs(L.battle().foeParty) do out[i] = Pokemon.name(mon.species) .. " " .. mon.level end
    return table.concat(out, ", ")
  end
  -- L.toCommand, with a picture when `needle` is the battle's text.
  local Ui = require("src.core.game3.battle.ui")
  -- A trainer's own words are in the log as a table (text with its colour).
  local TextIR = require("src.core.game3.scripting.text_ir")
  local function words(entry)
    if type(entry) ~= "table" then return tostring(entry) end
    return tostring(TextIR.toPlain(entry, { playerName = sess().name }))
  end
  local battleSaid, heard = {}, 0 -- the battle's text since the last battle began
  local function toCommand(needle, name)
    local lastTap, taken, ending = 0, 0, false
    for f = 1, 9000 do
      if L.atCommand() then L.wait(10) return true end
      if not Battle.isActive() then return false end
      local log = Ui.log()
      if #log < heard then heard = 0 end
      for i = heard + 1, #log do battleSaid[#battleSaid + 1] = words(log[i]) end
      heard = #log
      if Ui.dialogPending() and f - lastTap >= 14 then
        -- The closing lines are queued together: a picture of each page from the needle's on.
        ending = ending or L.said(battleSaid, needle)
        if ending and taken < 3 then taken = taken + 1; L.wait(30); shot(name .. taken) end
        lastTap = f
        L.tap("a")
      elseif f - lastTap >= 90 then
        lastTap = f
        L.tap("a")
      else
        L.wait(1)
      end
    end
    L.shot("stuck-battle.png")
    return L.check(false, "battle reached a command menu")
  end
  -- Lose: every hit on the player's last Pokemon is the last one.
  local function lastOneStanding() -- before the battle: it takes the party as it is
    for i = 2, #sess().party do sess().party[i].hp = 0 end
    sess().party[1].hp = 1
  end
  local function lose(tag)
    local turns = 0
    battleSaid, heard = {}, 0
    repeat
      local st = L.battle()
      st.player.mon.hp = 1
      st.enemy.mon.hp = st.enemy.mon.maxHp
      turns = turns + 1
      if turns == 1 then shot(tag .. "-battle") end
      L.useMove(4)
    until not toCommand("come back", tag .. "-oak-wins") or turns > 30
    L.check(turns <= 30, tag .. ": the battle was lost in " .. turns .. " turns")
  end
  local function win(tag)
    local turns = 0
    battleSaid, heard = {}, 0
    repeat
      L.foeToOneHp()
      L.healPlayer()
      turns = turns + 1
      if turns == 1 then shot(tag .. "-battle") end
      L.useMove(4) -- AERIAL ACE never misses
    until not toCommand("Splendid", tag .. "-oak-loses") or turns > 60
    L.check(turns <= 60, tag .. ": the battle was won in " .. turns .. " turns")
  end

  if phase == "play" then
    if not L.boot("new") then return L.finish() end
    tbd = L.tbd(); ctx = tbd.ctx; S = ctx.C.songs
    if tbd.DayNight then tbd.DayNight.override = 12 end
    tbd.scenario("sendoff")
    L.wait(90)
    L.check(sess().map == VERMILION and Player.cellX == 24 and Player.cellY == 30 and Player.facing == "right" and oakOnDock(),
      "the Send-off start: on the dock facing OAK (" .. where() .. ")")
    L.check(song() == S.MUS_VERMILLION, "Vermilion's song (" .. song() .. ")")
    shot("dock")

    -- The ferry sailor, between the Summons and the voyage, points to OAK instead
    -- of saying the ship has sailed (issue 60): spoken to, and walked into.
    local function sailor(tag)
      local lines = scene(tag, quiet)
      L.saidInOrder(lines, { "The ship for JOHTO is ready to sail.", "PROF. OAK is holding your ticket.",
        "Speak to him when you're ready." }, tag .. ": the sailor points to OAK")
      L.check(not L.said(lines, "set sail"), tag .. ": he does not say the ship has set sail")
      L.check(quiet() and not Battle.isActive(), tag .. ": the player is free again (" .. where() .. ")")
      shot(tag .. "-after")
    end
    -- As in a real save: the player has had the S.S. TICKET and seen the S.S. ANNE
    -- leave (the debug start, in the ROM too, sets neither).
    ctx.setVar("VAR_MAP_SCENE_VERMILION_CITY", 3)
    ctx.setFlag("FLAG_GOT_SS_TICKET", true)
    L.check(L.goTo(24, 32) == "there", "walked to the sailor (" .. where() .. ")")
    L.face("down")
    L.tap("a")
    sailor("sailor-talk")
    L.check(L.goTo(23, 32) == "there", "beside the gangway (" .. where() .. ")")
    game.input.state.down = true
    for _ = 1, 40 do if L.event() then break end L.wait(1) end
    game.input.state.down = false
    sailor("sailor-gangway")
    game.input.state.down = true -- what the script leaves possible: on down the gangway
    for _ = 1, 90 do if sess().map ~= VERMILION or L.event() then break end L.wait(1) end
    game.input.state.down = false
    L.wait(120)
    L.note("after the sailor, walking on down leads to " .. where())
    shot("sailor-walk-on")
    if sess().map ~= VERMILION then
      L.restartScenario("sendoff")
      L.wait(60)
    end
    L.goTo(24, 30)
    L.face("right")
    L.check(Player.cellX == 24 and Player.cellY == 30, "back before OAK (" .. where() .. ")")

    -- NO.
    local lines = challenge("no", "b")
    L.saidInOrder(lines, { READY[1], READY[2], READY[3], READY[4], "OAK: Take your time. Choose the team you trust the most." }, "NO: OAK waits")
    L.check(quiet() and not Battle.isActive() and oakOnDock(), "NO: no battle, the player is free")

    -- YES, and lost.
    local money = sess().money
    local pages
    lastOneStanding()
    lines, pages = challenge("lost", "a")
    L.saidInOrder(lines, { READY[1], READY[4], SHOW[1], SHOW[2] }, "YES: OAK asks for the battle")
    local st = L.battle()
    L.check(st.trainerId == ctx.C.trainers.TRAINER_PKMN_PROF_PROF_OAK, "VAR_STARTER_MON 0: OAK's Venusaur team, trainer " .. tostring(st.trainerId))
    L.check(foeParty() == "TAUROS 70, EXEGGUTOR 71, ARCANINE 72, GYARADOS 73, DRAGONITE 74, VENUSAUR 75", "his party: " .. foeParty())
    L.check(song() == S.MUS_VS_TRAINER, "the trainer battle song (" .. song() .. ")")
    lose("lost")
    lines = scene("lost-after", quiet, { { "back-on-the-dock", function() return not Battle.isActive() and not Fade.isActive() end } })
    L.saidInOrder(battleSaid, { "BLAZE fainted!", "OAK: TAUROS, come back!", "Hm. Not quite yet, LOUIE." }, "the loss: he calls TAUROS back, then his words on winning")
    local whiteOut = L.said(battleSaid, "whited out") or L.said(battleSaid, "panicked") or L.said(battleSaid, "scurried")
      or L.said(lines, "whited out") or L.said(lines, "scurried")
    L.check(not whiteOut, "no white-out text")
    L.saidInOrder(lines, { "OAK: JOHTO will ask more of you than that.",
      "I have healed your POKéMON. Train a little more, and try me", "again whenever you like." }, "after the loss: OAK's advice")
    L.check(sess().map == VERMILION and Player.cellX == 24 and Player.cellY == 30 and oakOnDock(), "still on the dock with OAK (" .. where() .. ")")
    L.check(sess().money == money, "the loss cost nothing: " .. sess().money)
    L.check(#sess().party == 6 and healthy(), "the party is healed")
    L.check(song() == S.MUS_VERMILLION, "Vermilion's song is back (" .. song() .. ")")
    L.check(not ctx.flag("FLAG_LOCKOUT_ACTIVE") and not ctx.state().stolen, "nothing is stolen yet")
    shot("lost-free")
    L.check(game:saveGame() ~= false, "saved")
    L.wait(30)
    return L.finish()
  end

  ------------------------------------------------------------------ resume
  if not L.continueThroughTitle() then return L.finish() end
  tbd = L.tbd(); ctx = tbd.ctx; S = ctx.C.songs
  if tbd.DayNight then tbd.DayNight.override = 12 end
  L.wait(30)
  L.check(sess().map == VERMILION and oakOnDock(), "CONTINUE: OAK still waits on the dock (" .. where() .. ")")
  shot("continued")

  -- OAK's other teams, by the Kanto starter the player chose (also lost: free).
  for _, case in ipairs({ { 1, "TRAINER_PKMN_PROF_PROF_OAK_BLASTOISE", "BLASTOISE" }, { 2, "TRAINER_PKMN_PROF_PROF_OAK_CHARIZARD", "CHARIZARD" } }) do
    ctx.setVar("VAR_STARTER_MON", case[1])
    local money = sess().money
    lastOneStanding()
    challenge("starter" .. case[1], "a")
    local st = L.battle()
    local last = st.foeParty[#st.foeParty]
    L.check(st.trainerId == ctx.C.trainers[case[2]] and Pokemon.name(last.species) == case[3] and last.level == 75,
      ("VAR_STARTER_MON %d: trainer %s, ace %s %d (%s)"):format(case[1], tostring(st.trainerId), Pokemon.name(last.species), last.level, foeParty()))
    L.check(Trainers.get(st.trainerId).name == "OAK", "he is OAK")
    lose("starter" .. case[1])
    scene("starter" .. case[1] .. "-after", quiet)
    L.check(sess().money == money and healthy() and oakOnDock(), "lost again for free, healed")
  end
  ctx.setVar("VAR_STARTER_MON", 0)

  -- Won.
  local money = sess().money
  local lines = challenge("won", "a")
  L.saidInOrder(lines, { READY[1], READY[4], SHOW[2] }, "the retry: OAK asks again")
  win("won")
  L.check(sess().money == money + 7500, ("prize money 25 x 75 x 4 = 7500: %d to %d"):format(money, sess().money))
  -- Hurt somebody so that "Let me see to your POKeMON" has something to heal.
  sess().party[2].hp = 1
  local farewell, fadeMap, fadeText, fadeFrames
  local horn = 0
  local playSe = Audio.playSe
  Audio.playSe = function(id, ...)
    if tonumber(id) == S.SE_SS_ANNE_HORN then horn = horn + 1 end
    return playSe(id, ...)
  end
  local pages
  lines, pages = scene("board", function() return sess().map == CABIN and Message.isOpen() and not Message.isTyping() end, {
    { "back-on-the-dock", function() return not Battle.isActive() and not Fade.isActive() end },
    { "fade-to-black", function()
      farewell = farewell or (Message.isOpen() and tostring(Message.currentPage() or ""):find("off you go", 1, true) ~= nil)
      local fading = farewell and Fade.isActive() and sess().map == VERMILION
      if fading then fadeMap, fadeText, fadeFrames = sess().map, Message.isOpen(), (fadeFrames or 0) + 1 end
      return fading and fadeFrames >= 8
    end },
    { "black", function() return fadeMap ~= nil and not Fade.isActive() and sess().map == VERMILION end },
    { "cabin-arrives", function() return sess().map == CABIN end },
  }, true)
  L.saidInOrder(battleSaid, { "Player defeated", "Splendid! Simply splendid!", "for winning!" }, "the win: his words on losing")
  L.saidInOrder(lines, { "OAK: You have grown far beyond anything I could teach you.", "Let me see to your POKéMON…", "There. Fighting fit, all of them.",
    "Give my regards to PROF. ELM. Now, off you go!" }, "after the win: OAK sends the player aboard")
  L.check(pageSong(pages, "You have grown far beyond") == S.MUS_VERMILLION, "Vermilion's song under his farewell")
  Audio.playSe = playSe
  L.check(horn == 1, "the ship's horn sounds once (SE_SS_ANNE_HORN x" .. horn .. ")")
  L.check(fadeMap == VERMILION and fadeText == false, "the screen fades on the dock with no text box open")
  L.check(sess().map == CABIN and Player.cellX == 2 and Player.cellY == 4, "the script's own warp: the cabin at 2,4 (" .. where() .. ")")
  L.check(healthy(), "special HealPlayerParty: the party that boards is healthy")
  L.check(L.said(lines, "The ship left VERMILION HARBOR"), "the Theft's first line shows in the cabin")
  L.check(song() == S.MUS_SS_ANNE, "the cabin's song, MUS_SS_ANNE (" .. song() .. ")")
  L.check(#sess().party == 6 and not ctx.state().stolen, "the team that won is aboard, nothing stolen yet")
  shot("cabin-first-line")
  L.finish()
end
