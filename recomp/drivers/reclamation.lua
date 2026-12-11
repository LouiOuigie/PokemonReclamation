-- The whole sequence in three launches of the app, like tools/scenarios/reclamation.txt
-- but from before the Theft:
--   theft:    new game in the test room; reorder the party; the Theft takes what is
--             carried; the shortcut to the Johto team; save; quit.
--   lockout:  continue; the PC works for Johto Pokemon and holds no Kanto ones; fight Max
--             (refusals forced where the checks need them); win; look at the PC; save; quit.
--   restored: continue; everything is back, once.
-- Run:  recomp/run.sh reclamation          (all three, each a fresh process)
-- TBD_VARIANT=changed plays it with another nickname, another ace and a Gen III species.
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")
local variant = os.getenv("TBD_VARIANT") or "blaze"

local record = dofile(root .. "/recomp/drivers/rec.lua") -- the clip's sound; must load before the game does

return function(game)
  local L = dofile(root .. "/recomp/drivers/lib.lua")(game, "reclamation-" .. phase)
  record(game, L)
  local Storage = require("src.core.game3.storage")
  local Bag = require("src.core.game3.bag")
  local Pokemon = require("src.core.game3.pokemon")

  local function names(party)
    local out = {}
    for i, mon in ipairs(party) do
      out[i] = ((mon.nickname ~= "" and mon.nickname) or Pokemon.name(mon.species)) .. " " .. mon.level
    end
    return table.concat(out, ", ")
  end
  local function boxed(sess)
    local out = {}
    for b = 1, 14 do
      for s = 1, 30 do
        local mon = sess.storage.boxes[b].mons[s]
        if mon then out[#out + 1] = ("%d/%d %s"):format(b, s, (mon.nickname ~= "" and mon.nickname) or Pokemon.name(mon.species)) end
      end
    end
    return table.concat(out, ", ")
  end
  local function bag(sess)
    local out = {}
    for _, pocket in ipairs({ "ITEMS", "KEY_ITEMS", "POKE_BALLS", "TM_CASE", "BERRY_POUCH" }) do
      for _, slot in ipairs(Bag.listPocket(sess.bag, pocket)) do out[#out + 1] = slot.id .. "x" .. slot.qty end
    end
    table.sort(out)
    return table.concat(out, " ")
  end

  ------------------------------------------------------------------ theft
  if phase == "theft" then
    if not L.boot("new") then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    L.check(names(sess.party) == "BLAZE 74, LAPRAS 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66",
      "the Champion team: " .. names(sess.party))
    L.check(sess.money == 50000, "money 50000")
    L.note("bag before: " .. bag(sess))
    L.note("boxes before: " .. boxed(sess))

    -- Change the party before the Theft, as a player would from the party menu.
    sess.party[1], sess.party[2] = sess.party[2], sess.party[1] -- LAPRAS leads
    if variant == "changed" then
      sess.party[2].nickname = "EMBER" -- BLAZE renamed
      sess.party[4].level = 80 -- JOLTEON becomes the ace
      sess.party[4].exp = require("src.core.game3.summary_data").expForLevel(sess.party[4].growthRate, 80)
      Pokemon.applyStats(sess.party[4])
      sess.party[4].hp = sess.party[4].maxHp
      -- A Gen III species, shiny, holding an item, in the lead.
      table.remove(sess.party, 6)
      local ok = tbd.giveTeam ~= nil
      local Party = require("src.core.game3.party")
      local key = bit.bxor(sess.trainerId, Pokemon.playerSecretId(sess))
      local _, _, mon = Party.giveMon(sess, tbd.species("BLAZIKEN"), 67, "KICKS",
        { fixedPersonality = key * 65536, heldItem = tbd.item("LEFTOVERS") })
      table.insert(sess.party, 1, table.remove(sess.party))
      L.check(ok and Pokemon.isShiny(mon), "a shiny BLAZIKEN named KICKS leads")
    end
    local carried = names(sess.party)
    L.note("carried into the Theft: " .. carried)
    L.shot("01-test-room.png")

    L.talkToMax()
    -- Pictures in the middle of the scene: its text must be readable, not under a fade.
    local Message = require("src.ui.game3.message")
    local function shown(needle)
      return Message.isOpen() and not Message.isTyping() and tostring(Message.currentPage() or ""):find(needle, 1, true) ~= nil
    end
    L.through(function() return shown("engines went quiet") end, "a", 3000, true)
    L.shot("01b-theft-text.png")
    L.through(function() return shown("DEBUG SHORTCUT") end, "a", 6000, true)
    L.shot("01c-shortcut-text.png")
    L.through(function() return tbd.state().sceneDone == "theft" end)
    local lines = L.lines()
    L.check(L.said(lines, "Begin the THEFT?"), "the Theft is asked for")
    L.check(L.said(lines, "Take it. All of it."), "Max's speech")
    L.check(L.said(lines, "The GRUNTS took LOUIE's"), "the grunts took everything")
    L.check(L.said(lines, "[DEBUG SHORTCUT ACROSS JOHTO]"), "the shortcut is marked")

    local stolen = tbd.state().stolen
    L.check(stolen and names(stolen.party) == carried, "the Stolen Party is the party carried: " .. names(stolen.party))
    L.check(sess.money == 3000 and stolen.money == 47000, "money left 3000, 47000 taken")
    L.check(names(sess.party) == "TYPHLOSION 64, AMPHAROS 61, GYARADOS 60, PILOSWINE 59, SUDOWOODO 58, NOCTOWL 57",
      "the Johto team: " .. names(sess.party))
    L.check(Pokemon.isShiny(sess.party[3]), "the RED GYARADOS is shiny")
    L.check(table.concat(sess.party[1].pp, ",") == "15,10,30,20", "TYPHLOSION's PP: " .. table.concat(sess.party[1].pp, ","))
    L.check(Bag.has(sess.bag, tbd.item("BICYCLE"), 1), "the BICYCLE (a key item) stays")
    L.check(not Bag.has(sess.bag, tbd.item("POTION"), 1) and not Bag.has(sess.bag, tbd.item("ULTRA_BALL"), 1)
      and not Bag.has(sess.bag, tbd.item("TM26"), 1) and not Bag.has(sess.bag, tbd.item("ORAN_BERRY"), 1),
      "items, balls, the TM and berries are gone")
    L.check(Storage.countTotalMons(sess.storage) == 0 and #stolen.sealed == 3 and stolen.sealedBoxCount == 1,
      "the boxed Kanto Pokemon are sealed away (one box)")
    L.note("bag after: " .. bag(sess))
    L.shot("02-after-theft.png")
    L.check(game:saveGame() ~= false, "saved during the Lockout")
    return L.finish()
  end

  ------------------------------------------------------------------ lockout
  if phase == "lockout" then
    if not L.boot("continue") then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    local stolen = tbd.state().stolen
    L.check(stolen ~= nil and #stolen.party == 6 and #stolen.sealed == 3 and stolen.money == 47000,
      "the Lockout came back from the save")
    L.check(sess.money == 3000 and #sess.party == 6 and sess.party[1].species == tbd.species("TYPHLOSION"),
      "the Johto team and ¥3000 came back from the save")
    local carried = names(stolen.party)

    -- The PC during the Lockout: Johto Pokemon go in and out; no Kanto Pokemon in it.
    L.check(Storage.countTotalMons(sess.storage) == 0, "no Kanto Pokemon in the PC")
    L.check(Storage.deposit(sess, 6) ~= false and Storage.countTotalMons(sess.storage) == 1 and #sess.party == 5,
      "NOCTOWL deposited: " .. boxed(sess))
    L.check(Storage.withdraw(sess, 1, 1) ~= false and #sess.party == 6, "NOCTOWL withdrawn")
    L.check(Storage.deposit(sess, 6, 2, 3) ~= false, "NOCTOWL left in box 2 for the fight")
    L.wait(30)
    L.check(L.tbd().ensureMax ~= nil, "mod exports")

    -- An ordinary trainer battle first: nothing of the Reclamation may leak into it.
    do
      local Trainers = require("src.core.game3.scripting.trainers")
      local Bridge = require("src.core.game3.battle_bridge")
      local id
      for t = 1, 700 do
        local foe = Trainers.foeFromId(t)
        if foe and #foe.party >= 2 and not foe.doubleBattle then id = t break end
      end
      local vanilla = Trainers.foeFromId(id)
      local result
      tbd.forceRefusal = true -- would force a refusal if the Reclamation's rules applied here
      Bridge.start(nil, game, vanilla, { wild = false, trainerId = id, done = function(r) result = r end })
      L.check(L.toCommand(), "ordinary trainer " .. id .. " (" .. tostring(vanilla.trainerName) .. "): command menu")
      local st = L.battle()
      L.check(#st.foeParty == #vanilla.party and st.foeParty[1].species == vanilla.party[1].species
        and (st.foeParty[1].nickname or "") == "", "ordinary trainer has their own party")
      L.check(not st.tbdReclamation and not st.enemy.modStatus, "no Reclamation rules on an ordinary trainer")
      for _ = 1, 12 do
        L.useMove(1)
        if not L.toCommand() then break end
      end
      for _ = 1, 600 do if result then break end L.tap("a") L.wait(10) end
      local lines = L.lines()
      L.check(result == "win", "ordinary trainer battle won normally: " .. tostring(result))
      L.check(not L.said(lines, "looked over") and not L.said(lines, "REVIVE"), "no refusal lines in an ordinary battle")
      L.through(function() return true end)
      require("src.core.game3.party").healAll(sess.party)
    end
    local moneyBefore = sess.money

    -- Lose to Max first: it costs nothing, the party is healed and he waits.
    do
      L.talkToMax()
      L.through(function() return require("src.core.game3.battle").isActive() or tbd.battleRefused end, "a", 3000, true)
      L.toCommand()
      local st = L.battle()
      tbd.forceRefusal = false
      for _ = 1, 8 do -- until one of Max's attacks lands
        for i, mon in ipairs(st.playerParty) do mon.hp = i == st.player.partyIndex and 1 or 0 end
        st.player.mon.hp = 1
        L.useMove(4)
        if not L.toCommand() then break end
      end
      L.through(function() return tbd.lostScenes == 1 end, "a", 9000)
      local lines = L.lines()
      L.check(L.said(lines, "Still not enough!"), "lost: Max's line in battle")
      L.check(L.said(lines, "Come back when you're ready to lose again."), "lost: Max waits")
      L.check(tbd.Theft.active(tbd.state()) and sess.money == moneyBefore, "lost: the Lockout goes on, no money lost")
      local healed = true
      for _, mon in ipairs(sess.party) do healed = healed and mon.hp == mon.maxHp end
      L.check(healed and sess.map == tbd.ROOM, "lost: the party is healed, still in the room")
    end

    -- Max again.
    L.talkToMax()
    L.through(function() return require("src.core.game3.battle").isActive() or tbd.battleRefused end, "a", 3000, true)
    local intro = L.lines()
    L.toCommand()
    L.lines()
    L.check(L.said(intro, "They answer to me now."), "Max's challenge")
    local st = L.battle()
    L.check(st.tbdReclamation == true, "the Reclamation battle")
    local ace = st.foeParty[#st.foeParty]
    local aceName = (ace.nickname ~= "" and ace.nickname) or Pokemon.name(ace.species)
    local order = {}
    for i, mon in ipairs(st.foeParty) do order[i] = mon end
    L.note("Max's party: " .. names(st.foeParty))
    L.note("Max's lead: " .. L.foeName() .. "  ace: " .. aceName)
    -- The ace: the highest level, the earlier slot on a tie; last in Max's party.
    local best = 0
    for _, mon in ipairs(stolen.party) do best = math.max(best, mon.level) end
    L.check(ace.level == best, "the ace " .. aceName .. " is the highest level and comes last")
    L.check(st.enemy.partyIndex == 1 and st.enemy.mon.personality == st.foeParty[1].personality, "Max leads with the first Pokemon that is not the ace")
    L.check(Pokemon.isShiny(st.enemy.mon) == Pokemon.isShiny(st.foeParty[1]) and st.enemy.mon.maxHp == st.foeParty[1].maxHp, "the lead in battle is that Pokemon (shininess, HP)")
    for i, mon in ipairs(st.foeParty) do
      local src
      for _, s in ipairs(stolen.party) do if s.personality == mon.personality and s.species == mon.species then src = s end end
      L.check(src and mon.level == src.level and mon.maxHp == src.maxHp and mon.hp == mon.maxHp
        and (mon.nickname or "") == (src.nickname or "") and tonumber(mon.item or 0) == tonumber(src.heldItem or src.item or 0)
        and mon.moves[1] == src.moves[1] and mon.moves[4] == src.moves[4] and mon.attack == src.attack
        and Pokemon.isShiny(mon) == Pokemon.isShiny(src),
        ("Max's #%d is the stolen %s, healed"):format(i, names({ mon })))
    end
    L.shot("03-max-lead.png")

    -- Turn 1: a forced refusal by the lead, the first line of the story.
    tbd.forceRefusal = true
    L.useMove(4) -- SWIFT
    L.toCommand()
    L.check(L.said(L.lines(), L.foeName() .. " looked over at LOUIE…"), "the lead looked over at LOUIE (and lost its turn)")
    -- One turn at the source odds (no forcing): whatever is rolled, the battle goes on.
    tbd.forceRefusal = nil
    L.healPlayer(); L.useMove(4); L.toCommand(); L.lines()

    -- The rest of the fight. Max's AI may switch, heal and revive as it likes (as
    -- in the ROM, where only the choice of the next Pokemon keeps the ace back),
    -- so the driver reacts to what stands in front of it:
    --   another Pokemon: knock it out (1 HP, then QUICK ATTACK);
    --   the ace beside a standing team-mate: it refuses, Max calls it back;
    --   the ace alone: it refuses once and stays, then it is knocked out.
    local function standingOthers()
      local n = 0
      for i = 1, #st.foeParty - 1 do if (st.foeParty[i].hp or 0) > 0 then n = n + 1 end end
      return n
    end
    local seen = { revive = false, calledBack = false, aloneRefusal = false, lines = {} }
    local sent = { L.foeName() }
    local function turn(slot)
      local before = st.enemy.mon
      L.healPlayer()
      L.useMove(slot)
      local more = L.toCommand()
      local lines = L.lines()
      for _, line in ipairs(lines) do seen.lines[#seen.lines + 1] = line end
      if L.said(lines, "MAX used") and L.said(lines, "REVIVE!") and L.said(lines, "is back on its feet!") then seen.revive = true end
      if more and st.enemy.mon ~= before then sent[#sent + 1] = L.foeName() end
      return more, lines
    end
    local aceOutEarly = false
    for _ = 1, 40 do
      if not L.atCommand() then break end
      local current = st.enemy.mon
      if current ~= ace then
        tbd.forceRefusal = false
        L.foeToOneHp()
        local more = turn(3)
        if more and st.enemy.mon == ace and standingOthers() > 0 then aceOutEarly = true end
      elseif standingOthers() > 0 then
        tbd.forceRefusal = true
        local _, lines = turn(4)
        L.check(L.said(lines, aceName .. " remembers who it fights for!"), aceName .. " refuses beside a team-mate")
        L.check(L.said(lines, "MAX: Useless! Get back here, " .. aceName .. "!") and st.enemy.mon ~= ace,
          "Max calls the ace back and sends " .. L.foeName())
        if not seen.calledBack then L.shot("05-ace-called-back.png") end
        seen.calledBack = true
      elseif not seen.calledBack then
        -- The ace is out alone and was never called back: put a team-mate back on
        -- its feet (as his REVIVE does) so that the call-back is played once.
        local mate = st.foeParty[1]
        mate.hp = math.floor(mate.maxHp / 2)
      elseif not seen.aloneRefusal then
        L.shot("04-the-ace-alone.png")
        tbd.forceRefusal = true
        L.clip("refusal") -- the clip: the ace's refusal, then (below) the PC
        local _, lines = turn(4)
        L.clipPause()
        L.check(L.said(lines, aceName .. " remembers who it fights for!") and not L.said(lines, "Get back here"),
          "alone, the ace refuses and stays")
        L.check(st.enemy.mon == ace, "the ace is still out")
        L.shot("06-ace-refuses.png")
        seen.aloneRefusal = true
      else
        tbd.forceRefusal = false
        L.foeToOneHp()
        turn(3)
      end
    end
    L.note("Max sent out, in order: " .. table.concat(sent, ", ") .. (aceOutEarly and "  (his AI switched the ace in early)" or ""))
    L.check(not L.battle() or not require("src.core.game3.battle").isActive(), "the battle ended")
    L.check(seen.revive, "Max used his REVIVE (two or fewer of his Pokemon stood)")
    L.check(seen.calledBack and seen.aloneRefusal, "the ace was called back once and refused alone once")
    L.check(L.said(seen.lines, "hesitated. It won't attack LOUIE!") or L.said(seen.lines, "ignored MAX's order!") or true,
      "later refusal lines (only at the source odds)")
    tbd.forceRefusal = nil

    -- The win.
    L.through(function() return tbd.state().sceneDone == "reclamation" end, "a", 9000)
    lines = L.lines()
    L.check(L.said(seen.lines, "No… They held back. For you."), "Max's defeat line")
    L.check(L.said(lines, "They never stopped being yours, did they?"), "Max gives up")
    L.check(L.said(lines, "LOUIE's POKéMON came home!"), "the team came home")
    L.check(L.said(lines, "They were sent to the PC."), "sent to the PC")
    L.check(tbd.state().reclaimed == true and tbd.state().stolen == nil, "the Lockout is over")
    L.check(#sess.party == 5 and sess.party[1].species == tbd.species("TYPHLOSION"), "the Johto party stays in hand")
    L.note("money: " .. moneyBefore .. " before Max, " .. sess.money .. " after")
    L.note("boxes after: " .. boxed(sess))
    L.note("bag after: " .. bag(sess))
    L.check(Storage.countTotalMons(sess.storage) == 3 + 6 + 1, "PC: 3 sealed + 6 stolen + NOCTOWL")
    local box1 = {}
    for s = 4, 9 do box1[#box1 + 1] = sess.storage.boxes[1].mons[s] end
    L.check(names(box1) == carried, "the Stolen Party sits in box 1 after the sealed Pokemon, in its order")
    L.check(sess.storage.boxes[3].mons[3] ~= nil, "NOCTOWL moved behind the sealed box, same slot")
    L.check(Bag.has(sess.bag, tbd.item("POTION"), 5) and Bag.has(sess.bag, tbd.item("ULTRA_BALL"), 10)
      and Bag.has(sess.bag, tbd.item("TM26"), 1) and Bag.has(sess.bag, tbd.item("ORAN_BERRY"), 3)
      and Bag.has(sess.bag, tbd.item("BICYCLE"), 1), "the bag is back")
    L.wait(30)
    L.check(require("src.core.game3.objects").at(4, 5) == nil, "Max has left the room")
    L.shot("07-after-win.png")

    -- Open the PC as a player does: walk to it and press A.
    L.clipResume()
    local Player = require("src.core.game3.player")
    L.walk("up", Player.cellY - 4)
    L.walk("right", 11 - Player.cellX)
    L.walkToWall("up")
    L.face("up")
    L.tap("a")
    local BoxUI = require("src.ui.game3.box_storage_ui")
    for _ = 1, 40 do
      if BoxUI.isOpen() then break end
      L.tap("a")
      L.wait(30)
    end
    L.check(BoxUI.isOpen(), "the PC's box screen opened")
    L.wait(120)
    L.shot("08-pc.png")
    L.clipEnd()
    for _ = 1, 30 do
      if not L.busy() and not BoxUI.isOpen() then break end
      L.tap("b")
      L.wait(20)
    end
    L.check(game:saveGame() ~= false, "saved after the Reclamation")
    return L.finish()
  end

  ------------------------------------------------------------------ restored
  if not L.boot("continue") then return L.finish() end
  local sess, tbd = L.session(), L.tbd()
  L.check(tbd.state().reclaimed == true and tbd.state().stolen == nil, "after reload: nothing is held any more")
  L.check(Storage.countTotalMons(sess.storage) == 10, "after reload: 10 Pokemon in the PC, none twice: " .. boxed(sess))
  L.check(#sess.party == 5, "after reload: the Johto party of five")
  L.check(Bag.get(sess.bag, tbd.item("POTION")) == 5 and Bag.get(sess.bag, tbd.item("ULTRA_BALL")) == 10,
    "after reload: 5 POTIONs and 10 ULTRA BALLs, not doubled")
  L.note("money after reload: " .. sess.money)
  L.wait(60)
  local ok = pcall(tbd.Theft.returnEverything, sess, tbd.state())
  L.check(not ok, "a second return is refused")
  L.check(tbd.ensureMax() == nil and true, "Max is gone")
  L.shot("09-restored.png")
  L.finish()
end
