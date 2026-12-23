-- scene: way-home
-- The way home (game/data/maps/MahoganyTown, PalletTown, PalletTown_PlayersHouse_1F;
-- special HomecomingSave; FireRed's credits), by progression from the Reclamation's
-- win in the same save.
--   home   `scenario reclamation`; the Reclamation won (the battle shortened: it is
--          scene_reclamation's subject); out of the hideout on foot (B3F, B2F, B1F,
--          the shop) into MAHOGANY TOWN; OAK and LANCE; NO, then DRAGONITE, LANCE,
--          OAK again and YES; PALLET TOWN; LANCE flies off, OAK walks to his LAB;
--          the save and the credits to their end (the reset).
--   mom    the title screen, CONTINUE: in front of the house; in to MOM; out again to
--          GOLD's visit; the world afterwards; save.
--   after  continue: the same world.
-- Not covered: the Magnet Train ride and KANTO's own changes (other scenes).
-- Run: tools/native.py run scene_way_home      Look: tools/native.py sheet .tbd/native/scene_way_home
-- phases: home mom after
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_way_home-" .. phase)
  local Storage = require("src.core.game3.storage")
  local Bag = require("src.core.game3.bag")
  local Pokemon = require("src.core.game3.pokemon")
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Battle = require("src.core.game3.battle")
  local Message = require("src.ui.game3.message")
  local Fade = require("src.ui.game3.fade")
  local Credits = require("src.ui.game3.credits")
  local Audio = require("src.core.game3.audio")

  local function name(mon) return (mon.nickname and mon.nickname ~= "" and mon.nickname) or Pokemon.name(mon.species) end
  local function names(party)
    local out = {}
    for i, mon in ipairs(party) do out[i] = name(mon) .. " " .. mon.level end
    return table.concat(out, ", ")
  end
  local function at(x, y) return Player.cellX == x and Player.cellY == y end
  local function person(x, y) local eo = Objects.at(x, y) return eo and not Objects.isPlayer(eo.localId) and eo or nil end
  local function facing(eo) return eo and tostring(eo.facing) end
  local function inOrder(lines, needles, label)
    local from, missing = 1, nil
    for _, needle in ipairs(needles) do
      local found
      for i = from, #lines do
        if lines[i]:gsub("\n", " "):find(needle, 1, true) then found = i break end
      end
      if not found then missing = needle break end
      from = found
    end
    if L.check(missing == nil, label .. (missing and (": missing or out of order: \"" .. missing .. "\"") or " (" .. #needles .. " fragments)")) then return true end
    for _, line in ipairs(lines) do L.note("said: " .. line:gsub("\n", " / ")) end
    return false
  end
  local shots = 0
  local function shot(label)
    shots = shots + 1
    L.shot(("%s%02d-%s.png"):format(phase == "home" and "1" or phase == "mom" and "2" or "3", shots, label))
  end
  local function pages(stop, label, answer, limit, midway)
    local n = 0
    return L.throughPages(stop, answer or "a", function() n = n + 1; shot(label .. "-" .. n) end, limit or 6000, midway)
  end
  local function song() return tostring(Audio._currentSong and Audio._currentSong.id or "none") end
  -- Talk to whoever stands at x,y from the tile below, beside or above.
  local function talkTo(x, y, fromX, fromY, direction)
    local how = L.goTo(fromX, fromY)
    L.check(how == "there", ("walked to %d,%d: %s (%s, event=%s)"):format(fromX, fromY, L.where(), tostring(how), tostring(L.event())))
    L.face(direction)
    L.wait(8)
    L.tap("a")
    L.wait(6)
  end

  ------------------------------------------------------------------ home
  if phase == "home" then
    if not L.startScenario("reclamation") then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    local ctx = tbd.ctx

    -- The Reclamation, shortened: every one of Max's Pokemon at its last point, no refusals.
    L.goTo(10, 9); L.step("up")
    L.through(function() return Battle.isActive() end, "a", 4000, true)
    tbd.forceRefusal = false
    for _ = 1, 80 do
      if not L.toCommand() then break end
      L.foeToOneHp(); L.healPlayer(); L.useMove(3)
    end
    tbd.forceRefusal = nil
    L.through(function() return ctx.var("VAR_RECLAMATION_SCENE") == 3 end, "a", 12000)
    L.settle()
    local won = L.lines()
    L.check(L.said(won, "and the BAG and money are back.") and not L.said(won, "The BAG had no room"),
      "with room in the BAG the script says nothing of the item PC")
    if not L.check(ctx.var("VAR_RECLAMATION_SCENE") == 3 and not ctx.flag("FLAG_LOCKOUT_ACTIVE") and Storage.countTotalMons(sess.storage) == 9,
      "the Reclamation is won: scene 3, no Lockout, 3 sealed + 6 stolen Pokemon in the PC") then return L.finish() end
    shot("office-after")

    -- Out on foot, the hideout's only way: B3F's stairs at 3,2 up to B2F, across to 27,2 and down to
    -- B3F's east side, its stairs at 27,14 up to B2F's south, 3,14 up to B1F, 27,2 up into the shop.
    local met = {}
    local function leg(x, y, map, label)
      -- The hideout's floor traps (a wild VOLTORB, GEODUDE or KOFFING) and cameras
      -- still work: whatever starts on the way is fought or read, then the walk goes on.
      local how
      for _ = 1, 12 do
        how = L.goTo(x, y)
        if how ~= "event" then break end
        met[#met + 1] = L.where()
        for _ = 1, 40 do
          if not L.event() then break end
          if Battle.isActive() then
            if L.toCommand(1500) then L.foeToOneHp(); L.healPlayer(); L.useMove(3) end
          else
            L.through(function() return Battle.isActive() or not L.event() end, "a", 3000, true)
          end
          L.wait(5)
        end
        L.settle()
      end
      L.settle()
      L.check(how ~= nil and sess.map == map, label .. ": " .. L.where())
      shot(label)
      return sess.map == map
    end
    if not (leg(3, 2, "FR_TEAM_ROCKET_BASE_B2F", "b2f-northwest") and leg(27, 2, "FR_TEAM_ROCKET_BASE_B3F", "b3f-east")
      and leg(27, 14, "FR_TEAM_ROCKET_BASE_B2F", "b2f-south") and leg(3, 14, "FR_TEAM_ROCKET_BASE_B1F", "b1f")
      and leg(27, 2, "FR_MAHOGANY_TOWN_MART", "the-shop")) then return L.finish() end
    L.note(#met .. " traps or cameras met on the way out: " .. table.concat(met, "; "))
    L.lines()
    L.goTo(4, 6)
    L.step("down"); L.step("down")

    -- MAHOGANY TOWN: OAK and LANCE are waiting.
    local OAK1 = { "OAK: LOUIE! There you are!", "LANCE called me the moment he", "found where MAX was hiding.", "…You have them back. I can see it", "in your face.",
      "I sent you to JOHTO to see what a", "CHAMPION could still learn. I", "never meant it to cost you", "everything. I am sorry.", "But look what you did with",
      "nothing! Eight BADGES. A LEAGUE.", "A whole team raised from its", "first step.", "LANCE: TEAM ROCKET is finished in", "JOHTO. That is your doing,", "CHAMPION.",
      "OAK: Your mother asks after you", "every day. LANCE's DRAGONITE can", "carry us all to PALLET TOWN.", "Shall we go home?" }
    local sawOak
    local n = 0
    L.throughPages(function() return ctx.var("VAR_RECLAMATION_SCENE") == 4 and not L.busy() end, "b", function(page)
      n = n + 1
      shot("mahogany-" .. n)
      if page:find("There you are", 1, true) then
        sawOak = true
        L.check(sess.map == "FR_MAHOGANY_TOWN" and at(11, 8) and Player.facing == "down", "out of the shop at 11,8, turned to face down: " .. L.where())
        local oak = person(11, 9)
        L.check(oak ~= nil and facing(oak) == "up", "OAK has walked up to 11,9")
        L.check(person(10, 10) ~= nil and person(12, 10) ~= nil, "LANCE (10,10) and his DRAGONITE (12,10) wait behind him")
      end
    end, 9000)
    local lines = L.lines()
    L.check(sawOak, "the homecoming began on stepping out of the shop")
    inOrder(lines, OAK1, "OAK's and LANCE's lines, in order")
    inOrder(lines, { "Shall we go home?", "OAK: Of course. Finish what you", "need to here. We will wait." }, "NO: they wait")
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 4 and sess.map == "FR_MAHOGANY_TOWN", "VAR_RECLAMATION_SCENE 4, still in MAHOGANY")
    shot("mahogany-waiting")

    -- The DRAGONITE, then LANCE (NO again), then OAK (YES).
    -- LANCE (NO again), into the shop and out, then the DRAGONITE, then OAK (YES).
    talkTo(10, 10, 10, 9, "down")
    pages(function() return true end, "lance-asks", "b")
    lines = L.lines()
    inOrder(lines, { "OAK: Your mother asks after you", "Shall we go home?", "OAK: Of course." }, "talking to LANCE asks again; NO again")
    L.check(not L.said(lines, "There you are"), "the first speech is not repeated")
    -- Leave the town's screen and come back: they still wait (scene 4).
    L.goTo(11, 8); L.step("up")
    L.settle()
    L.check(sess.map == "FR_MAHOGANY_TOWN_MART", "into the shop again: " .. L.where())
    L.step("down"); L.settle()
    L.check(sess.map == "FR_MAHOGANY_TOWN" and not L.event() and person(11, 10) ~= nil and person(10, 10) ~= nil and person(12, 10) ~= nil,
      "back outside: the three still wait (OAK back in line at 11,10), nothing starts by itself")
    shot("mahogany-back")
    talkTo(12, 10, 12, 9, "down")
    pages(function() return true end, "dragonite")
    L.check(L.said(L.lines(), "DRAGONITE: Bawoo!"), "DRAGONITE: Bawoo!")
    talkTo(11, 10, 11, 9, "down")
    local partyHurt = sess.party[1]
    partyHurt.hp = math.max(1, partyHurt.hp - 30) -- so that the heal before the credits shows
    n = 0
    L.throughPages(function() return sess.map == "FR_PALLET_TOWN" end, "a", function() n = n + 1; shot("oak-yes-" .. n) end, 6000, true)
    lines = L.lines()
    inOrder(lines, { "OAK: Your mother asks after you", "Shall we go home?", "LANCE: Then hold on tight!" }, "YES: LANCE: Then hold on tight!")
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 5, "VAR_RECLAMATION_SCENE 5")

    -- PALLET TOWN.
    local PALLET = { "OAK: PALLET TOWN. Nothing here", "has changed, has it?", "…Except you.", "You left a CHAMPION with nothing", "left to prove. You come back one",
      "who did it all again, from", "nothing.", "LANCE: I must get back to the", "LEAGUE. It has grown restless", "without its CHAMPION.", "Until we meet there, LOUIE.",
      "OAK: He is right, you know.", "KANTO has been busy while you", "were away. The GYM LEADERS have", "been training, and the LEAGUE is", "not what it was.",
      "But that is for another day.", "Go in. Your mother is waiting.", "Welcome home, LOUIE." }
    n = 0
    local lanceFlew, oakLeft, creditsSong
    L.throughPages(function()
      if person(5, 8) == nil and not lanceFlew and ctx.flag("FLAG_HIDE_PALLET_TOWN_LANCE") then lanceFlew = true; shot("pallet-lance-gone") end
      if ctx.flag("FLAG_HIDE_OAK_IN_PALLET_TOWN") and lanceFlew and not oakLeft then oakLeft = true; shot("pallet-oak-gone") end
      return Credits.isOpen()
    end, "a", function(page)
      n = n + 1
      shot("pallet-" .. n)
      if page:find("Nothing here", 1, true) then
        L.check(at(6, 8) and Player.facing == "right", "landed in front of the house (6,8), facing OAK: " .. L.where())
        local oak, lance = person(7, 8), person(5, 8)
        L.check(oak ~= nil and facing(oak) == "left", "OAK stands to the right (7,8), facing the player")
        L.check(lance ~= nil and facing(lance) == "right", "LANCE stands to the left (5,8), facing the player")
      elseif page:find("I must get back", 1, true) then
        L.check(Player.facing == "left", "the player has turned to LANCE")
      elseif page:find("He is right", 1, true) then
        L.check(Player.facing == "right" and person(5, 8) == nil, "LANCE is gone and the player faces OAK again")
      end
    end, 9000, true)
    lines = L.lines()
    inOrder(lines, PALLET, "PALLET TOWN's lines, in order")
    L.check(lanceFlew and oakLeft, "LANCE flew off, then OAK walked away")
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 6, "VAR_RECLAMATION_SCENE 6 before the credits")
    L.check(partyHurt.hp == partyHurt.maxHp, "the party was healed (special HealPlayerParty)")
    L.check(sess.healMap == "FR_PLAYERS_HOUSE_1F" or tostring(sess.healMap):find("PLAYERS_HOUSE", 1, true) ~= nil, "setrespawn: PALLET TOWN (" .. tostring(sess.healMap) .. ")")
    L.note("song as the credits open: " .. song())

    -- The credits, to their end. A picture every 20 seconds of game time.
    local frames, texts = 0, {}
    local lastText
    while Credits.isOpen() and frames < 60 * 60 * 12 do
      if frames % 1200 == 600 then shot(("credits-%02d"):format(math.floor(frames / 1200) + 1)) end
      local state = Credits.state()
      if state and state.text and state.text ~= lastText then
        lastText = state.text
        texts[#texts + 1] = tostring(type(state.text) == "table" and (state.text.title or state.text[1] or "") or state.text)
      end
      L.wait(1)
      frames = frames + 1
    end
    L.check(not Credits.isOpen() and frames > 60 * 60, ("the credits ran to their end: %d frames (%.1f minutes at real speed)"):format(frames, frames / 3600))
    L.note(#texts .. " credit screens")
    for _ = 1, 600 do if game.phase == "boot" then break end L.wait(1) end
    L.check(game.phase == "boot", "the credits end in a reset to the title screen")
    L.wait(120)
    shot("after-credits")
    return L.finish()
  end

  ------------------------------------------------------------------ mom
  if phase == "mom" then
    if not L.continueThroughTitle(function(stage) shot("title-" .. stage) end) then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    local ctx = tbd.ctx
    tbd.DayNight.override = 12
    L.settle()
    L.check(sess.map == "FR_PALLET_TOWN" and at(6, 8), "CONTINUE starts in front of the house in PALLET TOWN: " .. L.where())
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 6 and not L.event(), "VAR_RECLAMATION_SCENE 6; nothing starts outside")
    L.check(person(7, 8) == nil and person(5, 8) == nil, "OAK and LANCE are gone")
    shot("pallet-continue")
    local hurt = sess.party[1]
    hurt.hp = math.max(1, hurt.hp - 40)
    L.step("up")
    local MOM = { "MOM: LOUIE! You're home!", "PROF. OAK told me everything. The", "ship, TEAM ROCKET, all of it.", "And you went and became CHAMPION", "of JOHTO anyway. Of course you",
      "did.", "Now sit down. Nobody leaves this", "house until they've eaten.", "MOM: There. That's better.", "Your room is just as you left it.", "Welcome home, dear.", "MOM: Oh, and PROF. OAK has something", "for you. He wouldn't say what!",
      "Go and see him at his LAB once", "you've rested." }
    local n, faded = 0, false
    L.throughPages(function()
      if Fade.isActive() and not Message.isOpen() then faded = true end
      return ctx.var("VAR_RECLAMATION_SCENE") == 7 and not L.busy()
    end, "a", function(page)
      n = n + 1
      shot("mom-" .. n)
      if page:find("You're home", 1, true) then
        L.check(sess.map == "FR_PLAYERS_HOUSE_1F", "inside the house: " .. L.where())
        local mom = person(8, 4)
        L.check(mom ~= nil, "MOM is at the table (8,4), facing " .. tostring(facing(mom)))
      end
    end, 9000)
    L.settle()
    inOrder(L.lines(), MOM, "MOM's lines, in order")
    L.check(faded, "the screen faded for the rest between her two speeches")
    L.check(hurt.hp == hurt.maxHp, "MOM rested the team")
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 7, "VAR_RECLAMATION_SCENE 7")
    shot("mom-after")
    -- Out and in again: she does not repeat herself.
    L.goTo(4, 7); L.step("down"); L.step("down")
    -- Outside, GOLD is waiting (the Masters League's opening): once, then VAR_MASTERS_LEAGUE 1.
    local GOLD = { "GOLD: LOUIE! I found you!", "So this is PALLET TOWN. I wanted", "to see where you come from.", "It's just like NEW BARK TOWN.",
      "I was going to make you show me", "It's on every radio. They have an", "up at the INDIGO PLATEAU!", "certain CHAMPION, LOUIE.", "I'm going! I'll see you there!" }
    local g = 0
    L.throughPages(function() return ctx.var("VAR_MASTERS_LEAGUE") == 1 and not L.busy() end, "a", function()
      g = g + 1
      if g == 1 then
        local gold = person(7, 8)
        L.note(("%s; player faces %s; GOLD at 7,8 faces %s"):format(L.where(), tostring(Player.facing), tostring(gold and facing(gold))))
        L.check(gold ~= nil and facing(gold) == "left" and Player.facing == "right", "GOLD has walked up to the player outside the house")
      end
      shot("gold-" .. g)
    end, 6000)
    L.settle()
    inOrder(L.lines(), GOLD, "GOLD's lines, in order")
    L.check(person(7, 8) == nil and person(9, 8) == nil, "GOLD has run off")
    shot("gold-gone")
    L.check(sess.map == "FR_PALLET_TOWN", "out of the house: " .. L.where())
    L.step("up"); L.settle()
    L.check(sess.map == "FR_PLAYERS_HOUSE_1F" and not L.event(), "in again: no scene")
    for _, spot in ipairs({ { 9, 4, "left" }, { 8, 5, "up" }, { 8, 3, "down" } }) do -- whichever tile beside her is free
      if L.goTo(spot[1], spot[2], true) == "there" then
        L.face(spot[3]); L.wait(8); L.tap("a"); L.wait(6)
        break
      end
    end
    pages(function() return true end, "mom-again")
    local again = L.lines()
    L.check(not L.said(again, "You're home!") and #again > 0, "talking to MOM gives her ordinary lines")
    for _, line in ipairs(again) do L.note("MOM says: " .. line:gsub("\n", " / ")) end

    -- The world afterwards.
    local function world(label)
      L.check(ctx.var("VAR_KANTO_OPEN") == 1 and ctx.flag("FLAG_HIDE_KANTO_BLOCKERS"), label .. ": VAR_KANTO_OPEN 1, FLAG_HIDE_KANTO_BLOCKERS")
      L.check(not ctx.flag("FLAG_LOCKOUT_ACTIVE") and not ctx.flag("FLAG_SYS_PC_STORAGE_DISABLED") and ctx.state().stolen == nil, label .. ": no Lockout, the PC enabled, nothing held")
      L.check(ctx.var("VAR_RECLAMATION_SCENE") == 7, label .. ": VAR_RECLAMATION_SCENE 7 (the Magnet Train runs from 6)")
      L.check(Storage.countTotalMons(sess.storage) == 9 and names({ sess.storage.boxes[1].mons[4] }) == "BLAZE 74",
        label .. ": the PC holds the 3 sealed and 6 returned Pokemon, BLAZE first of the team")
      L.check(Bag.get(sess.bag, ctx.item("POTION")) == 5 and Bag.get(sess.bag, ctx.item("ULTRA_BALL")) == 10 and Bag.get(sess.bag, ctx.item("TM26")) == 1,
        label .. ": the old bag is there once")
      L.check(#sess.party == 6, label .. ": six in hand: " .. names(sess.party))
    end
    world("after MOM")
    L.check(ctx.flag("FLAG_HIDE_PALLET_TOWN_LANCE") and ctx.flag("FLAG_HIDE_OAK_IN_PALLET_TOWN") and ctx.flag("FLAG_HIDE_MAHOGANY_HOMECOMING") == ctx.flag("FLAG_HIDE_MAHOGANY_HOMECOMING"),
      "LANCE and OAK are hidden in PALLET TOWN")
    -- The PC is ordinary again: a Johto Pokemon in, an old one out.
    L.check(Storage.deposit(sess, 6) ~= false and Storage.countTotalMons(sess.storage) == 10, "NOCTOWL deposited")
    L.check(Storage.withdraw(sess, 1, 4) ~= false and name(sess.party[#sess.party]) == "BLAZE", "BLAZE withdrawn: back in the party")
    L.note("party now: " .. names(sess.party))
    L.check(game:saveGame() ~= false, "saved at home")
    return L.finish()
  end

  ------------------------------------------------------------------ after
  if not L.boot("continue") then return L.finish() end
  local sess, tbd = L.session(), L.tbd()
  local ctx = tbd.ctx
  L.check(sess.map == "FR_PLAYERS_HOUSE_1F", "continued in the house (an ordinary save): " .. L.where())
  L.check(ctx.var("VAR_RECLAMATION_SCENE") == 7 and ctx.var("VAR_KANTO_OPEN") == 1 and not ctx.flag("FLAG_LOCKOUT_ACTIVE") and ctx.state().stolen == nil,
    "after the reload: scene 7, KANTO open, no Lockout, nothing held")
  L.check(Storage.countTotalMons(sess.storage) == 9 and name(sess.party[#sess.party]) == "BLAZE" and #sess.party == 6,
    "after the reload: BLAZE in the party, 9 in the PC: " .. names(sess.party))
  L.settle()
  L.check(not L.event(), "no scene starts")
  shot("reloaded")
  L.finish()
end
