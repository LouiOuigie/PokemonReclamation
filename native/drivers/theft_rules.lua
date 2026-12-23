-- The Theft's rules on the imported game (native/mod/parts/theft.lua, a port of
-- game/src/theft.c), without the story scenes: the specials are called by the
-- ROM hack's own special numbers, as an imported script calls them.
--   take:      the `sendoff` start plus a berry and a TM; the lead changed; the
--              Theft; what is left and what is held; a Johto team; save.
--   lockout:   continue; the PC during the Lockout; Max's two parties; the
--              Reclamation battle (refusals, the ace kept back and called back,
--              the REVIVE); the return; a second return gives nothing; save.
--   restored:  continue; everything is there once.
-- Run: tools/native.py run theft_rules
-- phases: take lockout restored
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "theft_rules-" .. phase)
  local Storage = require("src.core.game3.storage")
  local Bag = require("src.core.game3.bag")
  local Pokemon = require("src.core.game3.pokemon")
  local Party = require("src.core.game3.party")
  local Natives = require("src.core.game3.scripting.natives")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Battle = require("src.core.game3.battle")

  local function name(mon) return (mon.nickname ~= "" and mon.nickname) or Pokemon.name(mon.species) end
  local function names(party)
    local out = {}
    for i, mon in ipairs(party) do out[i] = name(mon) .. " " .. mon.level end
    return table.concat(out, ", ")
  end
  local function boxed(sess)
    local out = {}
    for b = 1, 14 do
      for s = 1, 30 do
        local mon = sess.storage.boxes[b].mons[s]
        if mon then out[#out + 1] = ("%d/%d %s"):format(b, s, name(mon)) end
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

  if not L.boot(phase == "take" and "new" or "continue") then return L.finish() end
  local sess, tbd = L.session(), L.tbd()
  local ctx = tbd.ctx
  local C = ctx.C
  local item = function(n) return C.items["ITEM_" .. n] end
  -- A special by the ROM hack's own number, as `special NAME` in an imported script.
  local function special(specialName, script)
    local _, value, known = Natives.special(script or { stringVars = {}, specialVars = {} }, C.specials[specialName], nil)
    L.check(known == true, "special " .. specialName .. " (" .. C.specials[specialName] .. ") is the mod's")
    return value
  end

  ------------------------------------------------------------------ take
  if phase == "take" then
    -- battle_setup.c: a trainer the ROM hack added must not share a flag with a badge.
    Flags.setTrainerDefeated(Space.store, 800, true)
    L.check(Flags.isTrainerDefeated(Space.store, 800) and not ctx.flag("FLAG_BADGE01_GET"),
      "trainer 800 beaten: its own flag, not FLAG_BADGE01_GET")
    Flags.setTrainerDefeated(Space.store, 800, false)
    Flags.setTrainerDefeated(Space.store, 5, true)
    L.check(ctx.flag(C.flags.TRAINER_FLAGS_START + 5), "trainer 5 keeps FireRed's flag")
    Flags.setTrainerDefeated(Space.store, 5, false)

    tbd.scenario("sendoff")
    Bag.add(sess.bag, item("ORAN_BERRY"), 3)
    Bag.add(sess.bag, item("TM26"), 1)
    L.check(names(sess.party) == "BLAZE 74, LAPRAS 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66",
      "the Champion team: " .. names(sess.party))
    L.note("bag before: " .. bag(sess))
    L.note("boxes before: " .. boxed(sess))
    -- Change the party before the Theft, as a player would from the party menu.
    sess.party[1], sess.party[2] = sess.party[2], sess.party[1] -- LAPRAS leads
    sess.party[6].heldItem, sess.party[6].item = item("LEFTOVERS"), item("LEFTOVERS")
    local carried = names(sess.party)
    local ppUsed = sess.party[2] -- BLAZE has used FLAMETHROWER
    ppUsed.pp[1] = 3
    L.check(not ctx.flag("FLAG_LOCKOUT_ACTIVE") and ctx.flag("FLAG_SYS_POKEMON_GET"), "before: no Lockout, FLAG_SYS_POKEMON_GET set")

    special("TheftTakeEverything")

    local stolen = ctx.state().stolen
    L.check(stolen and names(stolen.party) == carried, "the Stolen Party is the party carried: " .. (stolen and names(stolen.party) or "none"))
    L.check(#sess.party == 0, "the party is empty")
    L.check(sess.money == 3000 and stolen.money == 47000, "money left 3000, 47000 taken")
    L.check(ctx.flag("FLAG_LOCKOUT_ACTIVE") and not ctx.flag("FLAG_SYS_POKEMON_GET"),
      "FLAG_LOCKOUT_ACTIVE set, FLAG_SYS_POKEMON_GET cleared")
    L.check(Bag.has(sess.bag, item("BICYCLE"), 1), "the BICYCLE (a key item) stays")
    L.check(not Bag.has(sess.bag, item("POTION"), 1) and not Bag.has(sess.bag, item("ULTRA_BALL"), 1)
      and not Bag.has(sess.bag, item("TM26"), 1) and not Bag.has(sess.bag, item("ORAN_BERRY"), 1),
      "items, balls, the TM and berries are gone")
    L.note("bag after: " .. bag(sess))
    L.check(Storage.countTotalMons(sess.storage) == 0 and #stolen.sealed == 3 and stolen.sealedBoxCount == 1
      and name(stolen.sealed[1]) == "PIDGEY" and name(stolen.sealed[3]) == "ZUBAT",
      "the three boxed Pokemon are sealed away in box order (one box)")
    L.check(tbd.Theft.active(ctx.state()), "the rules see a Stolen Party")

    local script = { stringVars = { "", "", "" } }
    special("BufferStolenPartyLead", script)
    L.check(script.stringVars[1] == "LAPRAS", "BufferStolenPartyLead: {STR_VAR_1} is " .. tostring(script.stringVars[1]))

    -- A Johto team for the next phase (the `reclamation` start's lead and two more).
    for _, spec in ipairs({ { "TYPHLOSION", 64, { "FLAMETHROWER", "EARTHQUAKE", "QUICK_ATTACK", "SWIFT" } },
      { "AMPHAROS", 61 }, { "NOCTOWL", 57 } }) do
      local _, _, mon = Party.giveMon(sess, C.species["SPECIES_" .. spec[1]], spec[2])
      for i, move in ipairs(spec[3] or {}) do
        mon.moves[i] = C.moves["MOVE_" .. move]
        mon.pp[i] = Pokemon.battleMove(mon.moves[i]).pp
        mon.maxPp[i] = mon.pp[i]
      end
    end
    ctx.setFlag("FLAG_SYS_POKEMON_GET", true)
    L.shot("01-after-theft.png")
    L.check(game:saveGame() ~= false, "saved during the Lockout")
    return L.finish()
  end

  ------------------------------------------------------------------ lockout
  if phase == "lockout" then
    local stolen = ctx.state().stolen
    L.check(stolen ~= nil and #stolen.party == 6 and #stolen.sealed == 3 and stolen.money == 47000,
      "the held goods came back from the save")
    L.check(ctx.flag("FLAG_LOCKOUT_ACTIVE") and sess.money == 3000 and #sess.party == 3, "the Lockout came back from the save")
    local carried = names(stolen.party)
    L.check(stolen.party[2].nickname == "BLAZE" and stolen.party[2].pp[1] == 3 and stolen.party[6].heldItem == item("LEFTOVERS"),
      "the Stolen Party kept its nickname, its used PP and its held item")

    -- The PC during the Lockout: Johto Pokemon go in and out; no Kanto Pokemon in it.
    L.check(Storage.countTotalMons(sess.storage) == 0, "no Kanto Pokemon in the PC")
    L.check(Storage.deposit(sess, 3, 2, 3) ~= false and #sess.party == 2, "NOCTOWL left in box 2: " .. boxed(sess))

    -- TrainerUsesStolenParty, through the hook the engine builds a trainer's party with.
    local Runtime = require("src.mods.Runtime")
    local function partyOf(trainer)
      return Runtime.call("trainer.party", function(_, _, party) return party end, 85, C.trainers[trainer], { { species = "RATTATA", level = 3 } })
    end
    local well, last = partyOf("TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL"), partyOf("TRAINER_EXECUTIVE_MAX_RECLAMATION")
    L.check(#well == 6 and well[1].level == 70 and well[2].nickname == "BLAZE" and well[2].pp[1] == well[2].maxPp[1],
      "Slowpoke Well: Max has the Stolen Party in its own order, PP restored")
    L.check(#last == 6 and last[6].nickname == "BLAZE" and last[1].level == 70 and last[5].level == 66,
      "the Reclamation: the same party with the ace BLAZE last")
    L.check(#partyOf("TRAINER_LEADER_BUGSY") == 1, "another trainer keeps their own party")

    -- The Reclamation battle, started as `trainerbattle` starts it.
    local Trainers = require("src.core.game3.scripting.trainers")
    local Bridge = require("src.core.game3.battle_bridge")
    local MAX = C.trainers.TRAINER_EXECUTIVE_MAX_RECLAMATION
    local record = Trainers.get(MAX)
    L.check(record.items[1] == item("FULL_RESTORE") and record.items[3] == item("REVIVE") and record.aiFlags == 7,
      "the imported trainer record has Max's items and AI flags")
    local result
    local ok, why = Bridge.start(nil, game, Trainers.foeFromId(MAX), {
      wild = false, trainerId = MAX, noWhiteout = true, done = function(r) result = r end,
    })
    L.check(ok, "the battle started" .. (ok and "" or ": " .. tostring(why)))
    L.toCommand()
    L.lines()
    local st = L.battle()
    L.check(st.tbdReclamation ~= nil, "the Reclamation's rules are on")
    local ace = st.foeParty[#st.foeParty]
    local aceName = name(ace)
    L.note("Max's party: " .. names(st.foeParty))
    L.check(aceName == "BLAZE" and ace.level == 74, "the ace BLAZE is last")
    L.check(st.enemy.partyIndex == 1 and st.enemy.mon.personality == st.foeParty[1].personality and L.foeName() == "LAPRAS",
      "Max leads with LAPRAS")
    L.check(Pokemon.isShiny(st.enemy.mon) == Pokemon.isShiny(st.foeParty[1]) and st.enemy.mon.maxHp == st.foeParty[1].maxHp
      and st.enemy.mon.otId == sess.trainerId, "the lead in battle is that Pokemon (original trainer, HP)")
    for i, mon in ipairs(st.foeParty) do
      local src
      for _, s in ipairs(stolen.party) do if s.personality == mon.personality and s.species == mon.species then src = s end end
      L.check(src and mon.level == src.level and mon.maxHp == src.maxHp and mon.hp == mon.maxHp
        and (mon.nickname or "") == (src.nickname or "") and tonumber(mon.item or mon.heldItem or 0) == tonumber(src.heldItem or src.item or 0)
        and mon.moves[1] == src.moves[1] and mon.moves[4] == src.moves[4] and mon.attack == src.attack
        and mon.ivs.atk == 31 and mon.evs.atk == 85 and (mon.abilityId or mon.ability) == (src.abilityId or src.ability)
        and mon.pp[1] == mon.maxPp[1],
        ("Max's #%d is the stolen %s, healed"):format(i, names({ mon })))
    end
    L.shot("02-max-lead.png")

    -- Turn 1: a forced refusal by the lead, the first line of the story.
    tbd.forceRefusal = true
    L.healPlayer(); L.useMove(4) -- SWIFT
    for _ = 1, 400 do
      if L.said({ table.concat(require("src.core.game3.battle.ui").log(), " ") }, "looked over") then break end
      L.wait(1)
    end
    L.wait(40)
    L.shot("03-refusal.png")
    L.toCommand()
    L.check(L.said(L.lines(), "LAPRAS looked over at LOUIE…"), "the lead looked over at LOUIE (and lost its turn)")
    -- One turn at the source odds (no forcing): whatever is rolled, the battle goes on.
    tbd.forceRefusal = nil
    L.healPlayer(); L.useMove(4); L.toCommand(); L.lines()

    -- The rest of the fight. Max's AI may switch, heal and revive as it likes, so
    -- the driver reacts to what stands in front of it:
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
      if L.said(lines, "MAX used") and L.said(lines, "REVIVE!") and L.said(lines, "is back on its feet!") then
        seen.revive = true
        local up = 0
        for _, mon in ipairs(st.foeParty) do if (mon.hp or 0) > 0 then up = up + 1 end end
        L.note("REVIVE used with " .. up .. " of Max's Pokemon standing afterwards")
      end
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
        L.check(L.said(lines, "TEAM ROCKET MAX sent out " .. L.foeName() .. "!"), "the switch-in line names his class and him")
        if not seen.calledBack then L.shot("04-ace-called-back.png") end
        seen.calledBack = true
      elseif not seen.calledBack then
        -- The ace is out alone and was never called back: put a team-mate back on
        -- its feet (as his REVIVE does) so that the call-back is played once.
        local mate = st.foeParty[1]
        mate.hp = math.floor(mate.maxHp / 2)
      elseif not seen.aloneRefusal then
        tbd.forceRefusal = true
        local _, lines = turn(4)
        L.check(L.said(lines, aceName .. " remembers who it fights for!") and not L.said(lines, "Get back here"),
          "alone, the ace refuses and stays")
        L.check(st.enemy.mon == ace, "the ace is still out")
        L.shot("05-ace-refuses.png")
        seen.aloneRefusal = true
      else
        tbd.forceRefusal = false
        L.foeToOneHp()
        turn(3)
      end
    end
    L.note("Max sent out, in order: " .. table.concat(sent, ", ") .. (aceOutEarly and "  (the ace came out early)" or ""))
    L.check(not aceOutEarly, "the ace was kept back while a team-mate stood")
    L.check(seen.revive, "Max used his REVIVE")
    L.check(seen.calledBack and seen.aloneRefusal, "the ace was called back once and refused alone once")
    tbd.forceRefusal = nil
    for _ = 1, 600 do if result then break end L.tap("a") L.wait(10) end
    L.check(result == "win", "the battle was won: " .. tostring(result))
    L.through(function() return true end)
    L.check(tbd.Theft.active(ctx.state()) and ctx.flag("FLAG_LOCKOUT_ACTIVE"), "winning the battle alone returns nothing (the script does)")

    -- What a loss costs during the Lockout: priced by the Johto badges alone.
    local Bridge3 = require("src.core.game3.battle_bridge")
    local function loss() return Bridge3.calcMoneyLossFrlg(sess) end
    local kanto = 0
    for i = 0, 7 do if ctx.flag(C.flags.FLAG_BADGE01_GET + i) then kanto = kanto + 1 end end
    local top = 1
    for _, mon in ipairs(sess.party) do top = math.max(top, mon.level) end
    L.check(kanto == 8 and loss() == top * 4 * 2, ("Lockout, no Johto badge: a loss costs %d x 4 x 2 whatever the %d Kanto badges: %d"):format(top, kanto, loss()))
    ctx.setFlag("FLAG_JOHTO_BADGE01_GET", true); ctx.setFlag("FLAG_JOHTO_BADGE02_GET", true)
    L.check(loss() == top * 4 * 6, ("with two Johto badges: %d x 4 x 6: %d"):format(top, loss()))
    ctx.setFlag("FLAG_JOHTO_BADGE01_GET", false); ctx.setFlag("FLAG_JOHTO_BADGE02_GET", false)

    -- TheftReturnEverything with a full Items pocket (issue 112): nothing is lost.
    local ItemsData = require("src.core.game3.items_data")
    local filler = 0
    for id = 1, 374 do
      if #Bag.listPocket(sess.bag, "ITEMS") >= 42 then break end
      if id ~= item("POTION") and ItemsData.pocketOf(id) == "ITEMS" and Bag.add(sess.bag, id, 1) then filler = filler + 1 end
    end
    L.check(#Bag.listPocket(sess.bag, "ITEMS") == 42 and not Bag.canAdd(sess.bag, item("POTION"), 5),
      "the Items pocket is full (" .. filler .. " other kinds)")
    local function inPC(id)
      for _, entry in ipairs(sess.storage.items) do if entry.id == id then return entry.qty end end
      return 0
    end
    local result = { stringVars = {}, specialVars = {} }
    local function varResult() return Flags.getVar(Space.store, result, C.vars.VAR_RESULT) end
    local pcBefore = inPC(item("POTION"))
    local moneyBefore = sess.money
    special("TheftReturnEverything", result)
    L.check(varResult() == 1, "VAR_RESULT is TRUE: something went to the item PC")
    L.check(Bag.get(sess.bag, item("POTION")) == 0 and inPC(item("POTION")) == pcBefore + 5, "the 5 POTIONs are in the item PC: " .. inPC(item("POTION")))
    L.check(ctx.state().stolen == nil and not ctx.flag("FLAG_LOCKOUT_ACTIVE"), "the Lockout is over")
    L.check(#sess.party == 2 and sess.party[1].species == C.species.SPECIES_TYPHLOSION, "the Johto party stays in hand")
    L.check(moneyBefore + 47000 == sess.money, "the money is back: " .. moneyBefore .. " + 47000 = " .. sess.money)
    L.note("boxes after: " .. boxed(sess))
    L.note("bag after: " .. bag(sess))
    L.check(Storage.countTotalMons(sess.storage) == 3 + 6 + 1, "PC: 3 sealed + 6 stolen + NOCTOWL")
    local box1 = {}
    for s = 4, 9 do box1[#box1 + 1] = sess.storage.boxes[1].mons[s] end
    L.check(names(box1) == carried, "the Stolen Party sits in box 1 after the sealed Pokemon, in its order")
    L.check(box1[2].pp[1] == box1[2].maxPp[1], "its PP is restored")
    L.check(sess.storage.boxes[3].mons[3] ~= nil, "NOCTOWL moved behind the sealed box, same slot")
    L.check(sess.storage.currentBox == 1, "the PC opens on the returned team")
    L.check(Bag.get(sess.bag, item("ULTRA_BALL")) == 10
      and Bag.get(sess.bag, item("TM26")) == 1 and Bag.get(sess.bag, item("ORAN_BERRY")) == 3
      and Bag.has(sess.bag, item("BICYCLE"), 1), "the bag is back")

    -- A second call returns nothing twice.
    special("TheftReturnEverything", result)
    L.check(Storage.countTotalMons(sess.storage) == 10 and sess.money == moneyBefore + 47000 and varResult() == 0
      and inPC(item("POTION")) == pcBefore + 5 and Bag.get(sess.bag, item("POTION")) == 0, "a second TheftReturnEverything gives nothing")
    ctx.state().testPotions = inPC(item("POTION"))
    local stillMax = partyOf("TRAINER_EXECUTIVE_MAX_RECLAMATION")
    L.check(#stillMax == 1, "with nothing stolen Max has the party of trainers.h (the stand-in)")
    L.shot("06-after-return.png")
    L.check(game:saveGame() ~= false, "saved after the Reclamation")
    return L.finish()
  end

  ------------------------------------------------------------------ restored
  L.check(ctx.state().stolen == nil and not ctx.flag("FLAG_LOCKOUT_ACTIVE"), "after reload: nothing is held any more")
  L.check(Storage.countTotalMons(sess.storage) == 10, "after reload: 10 Pokemon in the PC, none twice: " .. boxed(sess))
  L.check(#sess.party == 2, "after reload: the Johto party of two")
  local potions = 0
  for _, entry in ipairs(sess.storage.items) do if entry.id == item("POTION") then potions = entry.qty end end
  L.check(potions == ctx.state().testPotions and Bag.get(sess.bag, item("POTION")) == 0 and Bag.get(sess.bag, item("ULTRA_BALL")) == 10,
    "after reload: the POTIONs still in the item PC (" .. potions .. "), 10 ULTRA BALLs, not doubled")
  L.note("money after reload: " .. sess.money)

  -- A full PC at the Reclamation (issue 113): two slots are free for six Pokemon. The other four
  -- wait, and come when the PC is opened with room. Nobody is lost or doubled.
  local function fake(name)
    local mon = {}
    for k, v in pairs(sess.party[1]) do mon[k] = v end
    mon.nickname = name
    return mon
  end
  local function names()
    local out, seen = 0, {}
    for b = 1, Storage.TOTAL_BOXES_COUNT do
      for i = 1, Storage.IN_BOX_COUNT do
        local mon = sess.storage.boxes[b].mons[i]
        local n = mon and tostring(mon.nickname) or ""
        if n:match("^STOLEN") then out = out + 1; L.check(not seen[n], n .. " is there once"); seen[n] = true end
      end
    end
    return out
  end
  for b = 1, Storage.TOTAL_BOXES_COUNT do
    for i = 1, Storage.IN_BOX_COUNT do sess.storage.boxes[b].mons[i] = fake("FILLER") end
  end
  sess.storage.boxes[14].mons[29], sess.storage.boxes[14].mons[30] = nil, nil
  local party = {}
  for i = 1, 6 do party[i] = fake("STOLEN" .. i) end
  ctx.state().stolen = { party = party, bag = {}, sealed = {}, sealedBoxCount = 0, money = 0 }
  local result = { stringVars = {}, specialVars = {} }
  special("TheftReturnEverything", result)
  local function late() return Flags.getVar(Space.store, result, C.vars.VAR_0x8004) end
  L.check(late() == 4 and names() == 2 and #ctx.state().latecomers == 4, "a full PC: two came, four wait: " .. late())
  L.check(game:saveGame() ~= false, "saved while they wait")
  local BoxStorageUI = require("src.ui.game3.box_storage_ui")
  local function openPC() BoxStorageUI.show({ session = sess, mode = "withdraw" }); L.wait(30); BoxStorageUI.close(); L.wait(30) end
  openPC()
  L.check(names() == 2, "the PC opened while still full: nobody came")
  for i = 1, 3 do sess.storage.boxes[2].mons[i] = nil end
  openPC()
  L.check(names() == 5 and #ctx.state().latecomers == 1, "three slots freed: three more came")
  sess.storage.boxes[3].mons[7] = nil
  openPC()
  L.check(names() == 6 and ctx.state().latecomers == nil, "all six are home")
  L.finish()
end
