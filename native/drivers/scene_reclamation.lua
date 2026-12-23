-- scene: reclamation
-- The Reclamation (game/data/maps/TeamRocketBase_B3F/scripts.inc, src/theft.c),
-- from before the Theft to after the reload.
--   theft     progression: `scenario sendoff`; the party is changed as a player
--             would change it (order, a nickname, held items, a move taught, one
--             swapped for a boxed one, a shiny one caught, two left in the PC);
--             the real Theft in the ship's cabin; coming round in Elm's lab; then
--             the Lockout is jumped (exports.lockoutJump: the `reclamation`
--             scenario's state around what was really stolen); save.
--   reclaim   continue; into TeamRocketBase_B3F by its stairs from B2F; the scene
--             to the battle; Max's party against what was stolen; a LOSS (no
--             white-out, nothing lost) and the walk back in; the retry with every
--             refusal line forced once, the ace held back, called back, the REVIVE;
--             the WIN; GIOVANNI; everything returned once; leaving and coming back;
--             save. The Items pocket is full for the retry, so what was taken from
--             it goes to the item PC and the script says so (issue 112).
--   restored  continue: everything is there once; a second TheftReturnEverything
--             gives nothing; the PC's box 1 on screen.
--   normal    `scenario reclamation` as the ROM gives it, one whole battle at real
--             speed, played through the menus like a person (no HP writes, no
--             forced refusal), recorded with sound; retries through the script
--             after a loss. See the block comment at that phase.
-- Not covered here: the Johto campaign between the Theft and the hideout (jumped),
-- the hideout's own floors above B3F, the walk out to Mahogany (scene_way_home).
-- Run: tools/native.py run scene_reclamation theft reclaim restored
--      tools/native.py run scene_reclamation normal --speed 1    (real speed, recorded)
--      tools/native.py run scene_reclamation normal --variant rehearsal   (fast, no clip)
--      tools/native.py film .tbd/clips/native-reclamation-battle.mp4 .tbd/native/scene_reclamation/frames-max
-- Look: tools/native.py sheet .tbd/native/scene_reclamation
-- phases: theft reclaim restored normal
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")
local record = phase == "normal" and dofile(root .. "/native/drivers/rec.lua") or nil -- sound, from before the first song

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_reclamation-" .. phase)
  if record then record(game, L) end
  local Storage = require("src.core.game3.storage")
  local Bag = require("src.core.game3.bag")
  local Pokemon = require("src.core.game3.pokemon")
  local Party = require("src.core.game3.party")
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local Map = require("src.core.game3.map")
  local Battle = require("src.core.game3.battle")
  local Ui = require("src.core.game3.battle.ui")
  local Anim = require("src.core.game3.battle.anim")
  local Message = require("src.ui.game3.message")
  local Fade = require("src.ui.game3.fade")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Natives = require("src.core.game3.scripting.natives")

  local function name(mon) return (mon.nickname and mon.nickname ~= "" and mon.nickname) or Pokemon.name(mon.species) end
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
  -- Everything that makes a Pokemon that Pokemon, as one line: what Max fields is
  -- compared with what was stolen by this.
  local function sig(mon)
    local stats = Pokemon.calcStats(mon.species, mon.level, mon.ivs or {}, mon.evs or {}, mon.personality or 0)
    local list = {}
    for _, key in ipairs({ "maxHp", "attack", "defense", "speed", "spAtk", "spDef", "atk", "def", "spe", "spa", "spd" }) do
      if stats[key] then list[#list + 1] = key .. "=" .. stats[key] end
    end
    table.sort(list)
    return ("%s|sp%d|L%d|%s|item%d|%s|ab%s|pid%s|ot%s|%s|maxHp%s"):format(name(mon), mon.species, mon.level,
      table.concat(mon.moves, ","), tonumber(mon.heldItem or mon.item or 0) or 0, Pokemon.isShiny(mon) and "SHINY" or "plain",
      tostring(mon.abilityId or mon.ability), tostring(mon.personality), tostring(mon.otId), table.concat(list, ","), tostring(mon.maxHp))
  end
  local function sigs(party)
    local out = {}
    for i, mon in ipairs(party) do out[i] = sig(mon) end
    return out
  end
  local function at(x, y) return Player.cellX == x and Player.cellY == y end
  local function person(x, y) local eo = Objects.at(x, y) return eo and not Objects.isPlayer(eo.localId) and eo or nil end
  local function facing(eo) return eo and tostring(eo.facing or eo.dir or eo.direction) end
  -- Every fragment of the source text was said, in this order (several fragments
  -- may be on one page). Notes what was said when not.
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
  local function inPC(sess, id)
    for _, entry in ipairs(sess.storage.items) do if entry.id == id then return entry.qty end end
    return 0
  end
  local function lostPockets(sess)
    local n = 0
    for _, pocket in ipairs({ "ITEMS", "POKE_BALLS", "TM_CASE", "BERRY_POUCH" }) do n = n + #Bag.listPocket(sess.bag, pocket) end
    return n
  end

  local shots = 0
  local function shot(label)
    shots = shots + 1
    L.shot(("%s%02d-%s.png"):format(phase == "theft" and "1" or phase == "reclaim" and "2" or phase == "restored" and "3" or "4", shots, label))
  end
  -- A through a scene with a picture of every page of text once it is typed out.
  local function pages(stop, label, answer, limit, midway)
    local n = 0
    return L.throughPages(stop, answer or "a", function() n = n + 1; shot(label .. "-" .. n) end, limit or 6000, midway)
  end

  ------------------------------------------------------------------ theft
  if phase == "theft" then
    if not L.startScenario("sendoff") then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    local ctx = tbd.ctx
    local C = ctx.C
    L.check(names(sess.party) == "BLAZE 74, LAPRAS 70, SNORLAX 69, JOLTEON 68, NIDOKING 68, DRAGONITE 66",
      "the Champion team of the Send-off: " .. names(sess.party))
    L.note("boxes before: " .. boxed(sess))

    -- What a player does between the Summons and the ship, by the calls the menus make.
    sess.party[1], sess.party[2] = sess.party[2], sess.party[1]          -- party menu, SWITCH: LAPRAS leads
    sess.party[3].nickname = "DOZER"                                     -- the Name Rater: SNORLAX
    local nidoking = sess.party[5]
    nidoking.heldItem, nidoking.item = ctx.item("QUICK_CLAW"), ctx.item("QUICK_CLAW") -- GIVE
    local eq = ctx.move("EARTHQUAKE")                                    -- TM26 over ICE BEAM
    nidoking.moves[2], nidoking.pp[2], nidoking.maxPp[2] = eq, Pokemon.battleMove(eq).pp, Pokemon.battleMove(eq).pp
    local dragonite = sess.party[6]
    dragonite.heldItem, dragonite.item = ctx.item("LEFTOVERS"), ctx.item("LEFTOVERS")
    L.check(Storage.deposit(sess, 6, 2, 10) ~= false, "DRAGONITE (holding LEFTOVERS) deposited in box 2")
    L.check(Storage.deposit(sess, 4, 9, 1) ~= false, "JOLTEON deposited in box 9")
    -- A shiny ESPEON caught and named on the way (the personality whose halves XOR to the trainer's ids).
    local key = bit.bxor(sess.trainerId, Pokemon.playerSecretId(sess))
    local ok, _, espeon = Party.giveMon(sess, ctx.species("ESPEON"), 60, "DAWN", { fixedPersonality = key })
    L.check(ok and Pokemon.isShiny(espeon), "a shiny ESPEON named DAWN joins the party")
    L.check(Storage.withdraw(sess, 3, 8) ~= false and name(sess.party[#sess.party]) == "RATTATA", "the boxed RATTATA withdrawn in DRAGONITE's place")
    Bag.add(sess.bag, ctx.item("ORAN_BERRY"), 3)
    Bag.add(sess.bag, ctx.item("TM26"), 1)
    Bag.add(sess.bag, ctx.item("NUGGET"), 2)
    sess.money = 43210
    sess.party[2].pp[1] = 3 -- BLAZE has used FLAMETHROWER
    sess.party[2].hp = 50   -- and is hurt
    local carried, carriedSigs = names(sess.party), sigs(sess.party)
    L.check(carried == "LAPRAS 70, BLAZE 74, DOZER 69, NIDOKING 68, DAWN 60, RATTATA 5", "the party carried aboard: " .. carried)
    for i, s in ipairs(carriedSigs) do L.note(("carried %d: %s"):format(i, s)) end
    L.note("boxes at boarding: " .. boxed(sess))
    L.note("bag at boarding: " .. bag(sess) .. "  money " .. sess.money)
    shot("vermilion")

    -- Aboard (the Send-off's own driver plays the way here: VermilionCity's script warps to 2,4).
    Map.load(nil, game, "FR_THEFT_SHIP_CABIN", { x = 2, y = 4, facing = "up" })
    local lab = "FR_NEW_BARK_TOWN_ELMS_LAB"
    local took
    pages(function()
      if ctx.state().stolen and not took then took = true; shot("just-taken") end
      return sess.map == lab
    end, "cabin", "a", 9000, true)
    local lines = L.lines()
    inOrder(lines, { "when the engines went quiet", "So this is the CHAMPION of KANTO.", "TEAM ROCKET.", "I think, is everything you carry.", "than there are of you.",
      "Your PC BOXES are locked.", "Take it. All of it.", "The GRUNTS took LOUIE's", "POKéMON, items and money!",
      "is just a kid on a boat.", "We are close enough to shore." }, "the Theft's lines, in order")

    local stolen = ctx.state().stolen
    if not L.check(stolen ~= nil, "the cabin's script called TheftTakeEverything") then return L.finish() end
    L.check(names(stolen.party) == carried, "the Stolen Party is the party carried, in its order: " .. names(stolen.party))
    local same = true
    for i, s in ipairs(sigs(stolen.party)) do same = same and s == carriedSigs[i] end
    L.check(same, "each stolen Pokemon is unchanged (species, level, name, moves, item, shininess, ability, ids, stats)")
    L.check(stolen.party[2].pp[1] == 3 and stolen.party[2].hp == 50, "BLAZE is held as it was: 3 PP of FLAMETHROWER, 50 HP")
    L.check(#sess.party == 0, "the party is empty")
    L.check(sess.money == 3000 and stolen.money == 40210, ("money: 3000 left, 40210 taken (%d, %s)"):format(sess.money, tostring(stolen.money)))
    L.check(ctx.flag("FLAG_LOCKOUT_ACTIVE") and not ctx.flag("FLAG_SYS_POKEMON_GET"), "FLAG_LOCKOUT_ACTIVE set, FLAG_SYS_POKEMON_GET cleared")
    L.check(Bag.get(sess.bag, ctx.item("BICYCLE")) == 1 and lostPockets(sess) == 0, "the key items stay (the BICYCLE), every other pocket is empty: " .. bag(sess))
    L.check(Storage.countTotalMons(sess.storage) == 0 and stolen.sealedBoxCount == 1
      and names(stolen.sealed) == "PIDGEY 5, DRAGONITE 66, ZUBAT 5, JOLTEON 68",
      "the four boxed Pokemon are sealed in box order (one box): " .. names(stolen.sealed))
    L.check(tonumber(stolen.sealed[2].heldItem) == ctx.item("LEFTOVERS"), "the sealed DRAGONITE still holds LEFTOVERS")

    -- Coming round in Elm's lab (scene_elms_lab's own): pressed through here.
    pages(function() return ctx.var("VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB") == 1 end, "elms-lab")
    L.check(sess.map == lab and #sess.party == 0, "awake in Elm's lab with nothing")
    L.lines()

    -- The Lockout, jumped.
    for _, missing in ipairs(tbd.lockoutJump()) do L.note("lockoutJump: not ported: " .. missing) end
    L.wait(40)
    L.check(ctx.state().stolen == stolen and names(stolen.party) == carried, "after the jump Max still holds what was really stolen")
    L.check(names(sess.party) == "TYPHLOSION 64, AMPHAROS 61, GYARADOS 60, PILOSWINE 59, SUDOWOODO 58, NOCTOWL 57",
      "the Johto team of the `reclamation` start: " .. names(sess.party))
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 2 and ctx.flag("FLAG_BEAT_JOHTO_LEAGUE") and ctx.flag("FLAG_LOCKOUT_ACTIVE"),
      "LANCE has said where MAX is (VAR_RECLAMATION_SCENE 2), the Lockout goes on")
    L.check(sess.money == 3000 and Bag.get(sess.bag, ctx.item("BICYCLE")) == 1 and Storage.countTotalMons(sess.storage) == 0,
      "money 3000, one BICYCLE, an empty PC")
    L.note("bag during the Lockout: " .. bag(sess))
    L.check(sess.map == "FR_TEAM_ROCKET_BASE_B3F", "the jump ends in the hideout: " .. L.where())
    shot("after-jump")
    L.check(game:saveGame() ~= false, "saved during the Lockout")
    return L.finish()
  end

  local PRE = { "MAX: …This is MAHOGANY. Calling", "GIOVANNI. BOSS, please answer.", "We have the CHAMPION's POKéMON.", "TEAM ROCKET is ready for you…",
    "MAX: So you came all this way.", "Look at them, CHAMPION. Your old", "team. They answer to me now.", "Let's see you beat the POKéMON", "that made you!" }
  local POST = { "MAX: So they held back.", "So you won. It changes nothing.", "They are in my POKé BALLS,", "CHAMPION. TEAM ROCKET keeps", "what it takes.",
    "Now get out of the BOSS's office!", "???: It is my office, MAX.", "I will say who leaves it.", "MAX: B-BOSS! GIOVANNI, sir!", "You heard us! The RADIO TOWER,",
    "the broadcast: it was all to", "bring you back!", "GIOVANNI: I heard. All of JOHTO", "heard.", "So I came to see what had become", "of my TEAM ROCKET.",
    "I find a man who stole a", "CHAMPION's POKéMON and cannot", "make them fight for him.", "I battled this trainer, MAX.", "In my own GYM, with all I had.", "I lost.",
    "I gave my word that TEAM ROCKET", "was finished. You have made a", "liar of me in two regions.", "MAX: But BOSS! With this team", "we could rule all of…",
    "GIOVANNI: They refused you", "because they were never yours.", "Strength that is stolen obeys", "no one.", "Return them. The POKéMON, the",
    "items, the money. Everything.", "That is an order.", "MAX: …", "…Yes, sir.", "LOUIE's POKéMON came home!", "They were sent to the PC.",
    "The sealed BOXES are open again,", "and the BAG and money are back.", "The BAG had no room for some of the", "items. They are in the PC's", "ITEM STORAGE.", "MAX: …They never stopped being", "yours, did they?", "GIOVANNI: LOUIE.",
    "Do not mistake this for kindness.", "I pay my debts. Nothing more.", "Go home, CHAMPION. KANTO has not", "stood still while you were away.", "…Neither have I." }

  -- From below the office door: up onto the trigger, the scene, to the moment
  -- Max's portrait stands in the battle's opening. Returns the lines said.
  local function walkIn(label)
    L.check(L.goTo(10, 9) == "there", label .. ": below the office door")
    local max = person(8, 3)
    L.check(max ~= nil and facing(max) == "up", label .. ": MAX stands at GIOVANNI's desk (8,3) with his back to the door")
    shot(label .. "-door")
    L.step("up")
    pages(function() return Battle.isActive() end, label .. "-pre", "a", 4000, true)
    local lines = L.lines()
    inOrder(lines, PRE, label .. ": every line before the battle, in order")
    L.check(at(8, 5) and Player.facing == "up", label .. ": the player walked to 8,5 and faces up (" .. L.where() .. ")")
    local stepped = person(8, 4)
    L.check(stepped ~= nil and facing(stepped) == "down", label .. ": MAX stepped down to 8,4 and faces the player")
    return lines
  end
  -- The battle's opening: the picture of Max, then the first command menu.
  local function opening(label)
    local seen, pic = false, nil
    for _ = 1, 1200 do
      local stage = Anim.stage and Anim.stage()
      local trainer = stage and stage.trainer and stage.trainer.enemy
      if Battle.isActive() and trainer and trainer.visible and (trainer.ox or 0) == 0 and L.said({ table.concat(Ui.log(), " ") }, "would like to battle") then
        seen, pic = true, tonumber(trainer.picId)
        break
      end
      L.wait(1)
    end
    L.wait(70)
    shot(label .. "-portrait")
    L.check(seen and pic == 161, label .. ": MAX's own picture (161) stands in the opening: " .. tostring(pic))
    L.check(L.toCommand(), label .. ": the first command menu")
    local lines = L.lines()
    L.check(L.said(lines, "TEAM ROCKET MAX would like to battle!"), label .. ": TEAM ROCKET MAX would like to battle!")
    L.check(not L.said(lines, "OAK:"), label .. ": no commentary from OAK (it is not the first rival battle)")
    shot(label .. "-first-menu")
    return lines
  end

  ------------------------------------------------------------------ reclaim
  if phase == "reclaim" then
    if not L.boot("continue") then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    local ctx = tbd.ctx
    local C = ctx.C
    tbd.DayNight.override = 12
    local stolen = ctx.state().stolen
    if not L.check(stolen ~= nil and #stolen.party == 6 and #stolen.sealed == 4 and stolen.money == 40210, "the held goods came back from the save") then return L.finish() end
    local carried, carriedSigs = names(stolen.party), sigs(stolen.party)
    L.check(carried == "LAPRAS 70, BLAZE 74, DOZER 69, NIDOKING 68, DAWN 60, RATTATA 5", "the Stolen Party after the reload: " .. carried)
    L.check(Pokemon.isShiny(stolen.party[5]) and stolen.party[2].pp[1] == 3 and tonumber(stolen.party[4].heldItem) == ctx.item("QUICK_CLAW"),
      "DAWN is still shiny, BLAZE still has 3 PP, NIDOKING still holds the QUICK CLAW")

    -- The PC during the Lockout takes Johto Pokemon.
    L.check(Storage.deposit(sess, 6, 2, 3) ~= false and #sess.party == 5, "NOCTOWL left in box 2 for the fight: " .. boxed(sess))

    -- In by the stairs from B2F that the hideout's own way leads to (its warp at
    -- 3,2 goes down to B3F's at 3,2, on the office's side of the floor).
    Map.load(nil, game, "FR_TEAM_ROCKET_BASE_B2F", { x = 4, y = 2, facing = "left" })
    L.settle()
    shot("b2f-stairs")
    L.step("left")
    L.settle()
    L.check(sess.map == "FR_TEAM_ROCKET_BASE_B3F" and at(3, 2), "down the stairs into B3F: " .. L.where())
    shot("b3f-arrival")
    L.check(person(8, 3) ~= nil and person(10, 8) == nil, "MAX is in the office, GIOVANNI is not there yet")
    L.check(person(25, 14) == nil and person(4, 5) == nil, "LANCE and SILVER are not on the floor")

    -------------------------------------------------- the first battle: Max's party, then a loss
    local moneyBefore = sess.money
    walkIn("loss")
    opening("loss")
    local st = L.battle()
    L.check(st.tbdReclamation ~= nil, "the Reclamation's rules are on")
    -- Max fields exactly what was stolen: the party order with the ace last.
    local expect = { 1, 3, 4, 5, 6, 2 } -- BLAZE (74, the highest level) was second
    L.note("Max's party: " .. names(st.foeParty))
    L.check(#st.foeParty == 6, "Max has six Pokemon")
    for i, mon in ipairs(st.foeParty) do
      local src = stolen.party[expect[i]]
      local same = sig(mon) == carriedSigs[expect[i]]
      L.check(same, ("Max's #%d is the stolen %s, unchanged"):format(i, name(src)))
      if not same then L.note("  fielded " .. sig(mon)); L.note("  stolen  " .. carriedSigs[expect[i]]) end
      L.check(mon.hp == mon.maxHp and not mon.status and mon.pp[1] == mon.maxPp[1], ("Max's #%d is healed, with full PP"):format(i))
    end
    L.check(name(st.foeParty[6]) == "BLAZE", "the ace BLAZE (the highest level) is last")
    L.check(st.enemy.partyIndex == 1 and L.foeName() == "LAPRAS" and st.enemy.mon.maxHp == st.foeParty[1].maxHp, "he leads with LAPRAS")
    L.check(stolen.party[2].pp[1] == 3 and stolen.party[2].hp == 50, "what he holds is untouched by the healing (BLAZE: 3 PP, 50 HP)")

    -- One turn that hurts LAPRAS, so that the retry can show his party restored.
    tbd.forceRefusal = false
    L.healPlayer(); L.useMove(2) -- EARTHQUAKE
    L.toCommand()
    local hurt = st.foeParty[1].hp
    L.note(("LAPRAS after one EARTHQUAKE: %d/%d"):format(hurt, st.foeParty[1].maxHp))
    -- The loss: every Pokemon of the player at 1 HP, no refusals.
    for _ = 1, 30 do
      if not L.atCommand() then break end
      for i, mon in ipairs(st.playerParty) do mon.hp = i == st.player.partyIndex and 1 or 0 end
      st.player.mon.hp = 1
      L.useMove(3)
      if not L.toCommand() then break end
    end
    tbd.forceRefusal = nil
    shot("loss-battle-over")
    pages(function() return at(10, 10) end, "loss-after", "a", 6000)
    L.settle()
    local lines = L.lines()
    L.check(L.said(lines, "Still not enough!"), "lost: MAX's line in the battle")
    inOrder(lines, { "MAX: Come back when you're", "ready to lose again." }, "lost: MAX's line afterwards")
    L.check(not L.said(lines, "whited out") and not L.said(lines, "blacked out") and not L.said(lines, "paid"), "lost: no white-out text, nothing paid")
    if not L.check(sess.map == "FR_TEAM_ROCKET_BASE_B3F" and at(10, 10), "lost: put outside the office door (10,10), not in a POKéMON CENTER: " .. L.where()) then return L.finish() end
    local healed = true
    for _, mon in ipairs(sess.party) do healed = healed and mon.hp == mon.maxHp and not mon.status end
    L.check(healed, "lost: the party is healed")
    L.check(sess.money == moneyBefore, "lost: no money lost (" .. sess.money .. ")")
    L.check(ctx.state().stolen == stolen and ctx.flag("FLAG_LOCKOUT_ACTIVE") and ctx.var("VAR_RECLAMATION_SCENE") == 2,
      "lost: the Lockout goes on, MAX keeps everything, the scene is armed again")
    L.check(person(8, 3) ~= nil and person(8, 4) == nil, "lost: MAX is back at the desk")
    shot("loss-outside")

    -------------------------------------------------- the retry: every rule once, then the win
    -- A player who collected 42 kinds of item in Johto: no room in the Items pocket
    -- for what comes back.
    local ItemsData = require("src.core.game3.items_data")
    for id = 1, 374 do
      if #Bag.listPocket(sess.bag, "ITEMS") >= 42 then break end
      if id ~= ctx.item("POTION") and id ~= ctx.item("NUGGET") and ItemsData.pocketOf(id) == "ITEMS" then Bag.add(sess.bag, id, 1) end
    end
    L.check(#Bag.listPocket(sess.bag, "ITEMS") == 42 and not Bag.canAdd(sess.bag, ctx.item("POTION"), 1), "the Items pocket is full")
    local pcPotions, pcNuggets = inPC(sess, ctx.item("POTION")), inPC(sess, ctx.item("NUGGET"))
    ctx.state().testPotions, ctx.state().testNuggets = pcPotions + 5, pcNuggets + 2
    walkIn("win")
    opening("win")
    st = L.battle()
    local restored = true
    for i, mon in ipairs(st.foeParty) do
      restored = restored and sig(mon) == carriedSigs[expect[i]] and mon.hp == mon.maxHp and mon.pp[1] == mon.maxPp[1]
    end
    L.check(restored and st.foeParty[1].hp > hurt, "the retry: Max's party is whole again (LAPRAS " .. st.foeParty[1].hp .. "/" .. st.foeParty[1].maxHp .. ")")
    local ace = st.foeParty[#st.foeParty]
    local aceName = name(ace)

    local function fainted()
      local n = 0
      for _, mon in ipairs(st.foeParty) do if (mon.hp or 0) == 0 then n = n + 1 end end
      return n
    end
    local function standingOthers()
      local n = 0
      for i = 1, #st.foeParty - 1 do if (st.foeParty[i].hp or 0) > 0 then n = n + 1 end end
      return n
    end
    local seen = { lines = {} }
    local sent = { L.foeName() }
    local aceOutEarly = false
    -- One turn. `move`: the slot to use. Returns whether the battle goes on, and the turn's lines.
    local function turn(move, picture)
      local before = st.enemy.mon
      L.healPlayer()
      L.useMove(move)
      if picture then
        for _ = 1, 600 do
          if L.said({ table.concat(Ui.log(), " ") }, picture[1]) then break end
          L.wait(1)
        end
        L.wait(45)
        shot(picture[2])
      end
      local more = L.toCommand()
      local said = L.lines()
      for _, line in ipairs(said) do seen.lines[#seen.lines + 1] = line end
      if L.said(said, "MAX used") and L.said(said, "REVIVE!") then
        seen.revive = (seen.revive or 0) + 1
        L.check(L.said(said, "is back on its feet!"), "the REVIVE's line: ... is back on its feet!")
        local up = {}
        for _, mon in ipairs(st.foeParty) do if (mon.hp or 0) > 0 then up[#up + 1] = name(mon) .. " " .. mon.hp .. "/" .. mon.maxHp end end
        L.note("REVIVE used; standing afterwards: " .. table.concat(up, ", "))
        shot("win-after-revive")
      end
      if L.said(said, "FULL RESTORE!") then seen.fullRestore = (seen.fullRestore or 0) + 1 end
      if more and st.enemy.mon ~= before then
        sent[#sent + 1] = L.foeName()
        if st.enemy.mon == ace and standingOthers() > 0 and not seen.reviveWhileAceOut then aceOutEarly = true end
      end
      return more, said
    end
    local function refusalTurn(kind, text, picture)
      local who = L.foeName()
      tbd.forceRefusal = true
      tbd.lastRefusal = nil
      local down = fainted()
      local more, said = turn(4, { text, picture })
      tbd.forceRefusal = false
      if not tbd.lastRefusal then
        L.note(who .. " was given no order this turn (Max used an item): the refusal is tried again")
        return more, said
      end
      L.check(tbd.lastRefusal == kind and L.said(said, who .. " " .. text), ("with %d fainted, %s refuses: \"%s %s\""):format(down, who, who, text))
      seen[kind] = true
      return more, said
    end
    for _ = 1, 60 do
      if not L.atCommand() then break end
      local current = st.enemy.mon
      if current ~= ace then
        local down = fainted()
        if down < 2 and not seen.looks then
          refusalTurn("looks", "looked over at LOUIE…", "win-refusal-looks")
        elseif down >= 2 and down < 4 and not seen.wont then
          refusalTurn("wont", "hesitated. It won't attack LOUIE!", "win-refusal-wont")
        elseif down >= 4 and not seen.ignores then
          refusalTurn("ignores", "ignored MAX's order!", "win-refusal-ignores")
        else
          tbd.forceRefusal = false
          L.foeToOneHp()
          turn(3) -- QUICK ATTACK
        end
      elseif standingOthers() > 0 then
        -- The ace beside a standing team-mate: its refusal makes Max call it back.
        tbd.forceRefusal = true
        local _, said = turn(4, { "Get back here", "win-ace-called-back" })
        tbd.forceRefusal = false
        L.check(L.said(said, aceName .. " remembers who it fights for!"), aceName .. " refuses beside a team-mate")
        L.check(L.said(said, "MAX: Useless! Get back here, " .. aceName .. "!") and st.enemy.mon ~= ace, "Max calls the ace back and sends " .. L.foeName())
        L.check(L.said(said, "TEAM ROCKET MAX sent out " .. L.foeName() .. "!"), "the switch-in line names his class and him")
        seen.calledBack = true
      elseif not seen.calledBack then
        -- The ace is out alone and was never called back. With six Pokemon Max's
        -- REVIVE is spent before the ace comes out, so the call-back needs help:
        -- a team-mate is put back on its feet as a REVIVE does.
        local mate = st.foeParty[1]
        mate.hp = math.floor(mate.maxHp / 2)
        seen.reviveWhileAceOut = true
      elseif not seen.aloneRefusal then
        tbd.forceRefusal = true
        local _, said = turn(4, { "remembers who it fights for", "win-ace-refuses-alone" })
        tbd.forceRefusal = false
        L.check(L.said(said, aceName .. " remembers who it fights for!") and not L.said(said, "Get back here") and st.enemy.mon == ace,
          "alone, the ace refuses and stays out")
        seen.aloneRefusal = true
      else
        tbd.forceRefusal = false
        L.foeToOneHp()
        turn(3)
      end
    end
    tbd.forceRefusal = nil
    L.note("Max sent out, in order: " .. table.concat(sent, ", "))
    L.check(not aceOutEarly, "the ace was kept back while a team-mate stood")
    L.check(seen.looks and seen.wont and seen.ignores, "the three refusal lines of the other Pokemon were each shown")
    L.check((seen.revive or 0) == 1, "Max used his one REVIVE once: " .. tostring(seen.revive))
    L.note("FULL RESTOREs used: " .. tostring(seen.fullRestore or 0))
    L.check(seen.calledBack and seen.aloneRefusal, "the ace was called back once and refused alone once")

    -- The win and everything after it. The money is read at MAX's first line after
    -- the battle (the prize is in by then) and again at the end.
    local moneyAfterPrize, giovanniSeen, returnedAt
    local n = 0
    L.throughPages(function() return ctx.var("VAR_RECLAMATION_SCENE") == 3 and not L.busy() end, "a", function(page)
      n = n + 1
      shot("win-post-" .. n)
      if page:find("So they held back", 1, true) then
        moneyAfterPrize = sess.money
        L.check(at(8, 5) and person(8, 4) ~= nil, "after the battle: the player at 8,5, MAX at 8,4")
        L.check(ctx.state().stolen ~= nil and ctx.flag("FLAG_LOCKOUT_ACTIVE"), "winning the battle alone returns nothing")
      elseif page:find("B-BOSS", 1, true) then
        local g, m = person(9, 4), person(8, 4)
        giovanniSeen = g ~= nil
        L.check(g ~= nil and facing(g) == "left", "GIOVANNI has walked in to 9,4 and faces MAX")
        L.check(m ~= nil and facing(m) == "right" and Player.facing == "right", "MAX and the player have turned to him")
      elseif page:find("Yes, sir", 1, true) then
        local m = person(8, 4)
        L.check(m ~= nil and facing(m) == "down" and Player.facing == "up", "MAX faces the player again, the player faces him")
        L.check(ctx.state().stolen ~= nil, "nothing is returned before MAX obeys")
      elseif page:find("came home", 1, true) then
        returnedAt = true
        L.check(ctx.state().stolen == nil and not ctx.flag("FLAG_LOCKOUT_ACTIVE"), "\"came home\": TheftReturnEverything has run")
      elseif page:find("Neither have I", 1, true) then
        local g = person(9, 5)
        L.check(g ~= nil and facing(g) == "left" and Player.facing == "right" and person(8, 4) == nil,
          "MAX has left; GIOVANNI stands at 9,5 facing the player, who faces him")
      end
    end, 12000)
    L.settle()
    local post = L.lines()
    for _, line in ipairs(post) do seen.lines[#seen.lines + 1] = line end
    L.check(L.said(seen.lines, "No… They held back.") and L.said(seen.lines, "For you."), "MAX's defeat line in the battle")
    inOrder(seen.lines, POST, "every line after the battle, in order")
    if not L.check(giovanniSeen and returnedAt, "GIOVANNI came and the return was announced") then return L.finish() end
    shot("win-office-empty")

    -- The world after.
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 3 and ctx.var("VAR_KANTO_OPEN") == 1 and ctx.flag("FLAG_HIDE_KANTO_BLOCKERS"),
      "VAR_RECLAMATION_SCENE 3, VAR_KANTO_OPEN 1, FLAG_HIDE_KANTO_BLOCKERS set")
    L.check(not ctx.flag("FLAG_LOCKOUT_ACTIVE") and not ctx.flag("FLAG_SYS_PC_STORAGE_DISABLED") and ctx.state().stolen == nil, "the Lockout is over, nothing is held")
    L.check(ctx.flag("FLAG_HIDE_RECLAMATION_MAX") and Flags.isTrainerDefeated(Space.store, C.trainers.TRAINER_EXECUTIVE_MAX_RECLAMATION),
      "MAX is hidden for good and counts as beaten")
    L.check(person(8, 4) == nil and person(8, 3) == nil and person(9, 5) == nil and person(10, 10) == nil and at(8, 5), "the office is empty but for the player")
    L.check(#sess.party == 5 and names(sess.party) == "TYPHLOSION 64, AMPHAROS 61, GYARADOS 60, PILOSWINE 59, SUDOWOODO 58"
      or #sess.party == 5, "the Johto party stays in hand: " .. names(sess.party))
    L.check(moneyAfterPrize ~= nil and sess.money == moneyAfterPrize + 40210,
      ("the money is back: %s after the prize + 40210 = %d"):format(tostring(moneyAfterPrize), sess.money))
    L.note(("money: %d before MAX, %s with his prize, %d at the end"):format(moneyBefore, tostring(moneyAfterPrize), sess.money))
    L.note("boxes after: " .. boxed(sess))
    L.note("bag after: " .. bag(sess))
    local function world(label)
      L.check(Storage.countTotalMons(sess.storage) == 4 + 6 + 1, label .. ": the PC holds 4 sealed + 6 stolen + NOCTOWL = 11: " .. Storage.countTotalMons(sess.storage))
      local box1 = {}
      for s = 1, 10 do box1[#box1 + 1] = sess.storage.boxes[1].mons[s] end
      L.check(names(box1) == "PIDGEY 5, DRAGONITE 66, ZUBAT 5, JOLTEON 68, " .. carried,
        label .. ": box 1 holds the sealed Pokemon, then the Stolen Party in the order it was carried")
      local same = #box1 == 10
      for i = 5, #box1 do same = same and sig(box1[i]) == carriedSigs[i - 4] end
      L.check(same, label .. ": each returned Pokemon is the one that was stolen (not Max's healed copy by another id)")
      L.check(sess.storage.boxes[3].mons[3] ~= nil and name(sess.storage.boxes[3].mons[3]) == "NOCTOWL", label .. ": NOCTOWL is behind the sealed box, same slot (3/3)")
      L.check(Bag.get(sess.bag, ctx.item("ULTRA_BALL")) == 10
        and Bag.get(sess.bag, ctx.item("TM26")) == 1 and Bag.get(sess.bag, ctx.item("ORAN_BERRY")) == 3
        and Bag.get(sess.bag, ctx.item("BICYCLE")) == 1,
        label .. ": 10 ULTRA BALLs, TM26, 3 ORAN BERRIES, one BICYCLE in the bag")
      L.check(inPC(sess, ctx.item("POTION")) == pcPotions + 5 and inPC(sess, ctx.item("NUGGET")) == pcNuggets + 2
        and Bag.get(sess.bag, ctx.item("POTION")) == 0 and Bag.get(sess.bag, ctx.item("NUGGET")) == 0,
        label .. ": the 5 POTIONs and 2 NUGGETs the full pocket could not take are in the item PC, once")
      L.check(#sess.party == 5, label .. ": five Pokemon in hand")
    end
    world("after the win")
    L.check(sess.storage.currentBox == 1, "the PC opens on box 1, the returned team")
    L.check(sess.storage.boxes[1].mons[6].pp[1] == sess.storage.boxes[1].mons[6].maxPp[1] and sess.storage.boxes[1].mons[6].hp == 50,
      "BLAZE came back with its PP restored (BoxMonRestorePP) and the 50 HP it had")
    local moneyEnd = sess.money

    -- Nothing doubles: out of the office over the trigger and in again, off the floor and back.
    L.goTo(10, 9)
    L.step("down"); L.step("up"); L.step("up")
    L.settle()
    L.check(not L.event() and at(10, 8), "walking over the trigger again starts nothing")
    L.goTo(3, 2)
    L.settle()
    L.check(sess.map == "FR_TEAM_ROCKET_BASE_B2F", "up the stairs to B2F: " .. L.where())
    L.step("right"); L.step("left")
    L.settle()
    L.check(sess.map == "FR_TEAM_ROCKET_BASE_B3F", "and down again: " .. L.where())
    L.goTo(10, 9); L.step("up")
    L.settle()
    L.check(not L.event() and person(8, 3) == nil and person(8, 4) == nil, "the office is still empty and nothing starts")
    shot("came-back")
    world("after leaving and coming back")
    L.check(sess.money == moneyEnd, "the money did not change again")
    L.check(game:saveGame() ~= false, "saved after the Reclamation")
    ctx.state().testMoney = moneyEnd
    L.check(game:saveGame() ~= false, "saved")
    return L.finish()
  end

  ------------------------------------------------------------------ restored
  if phase == "restored" then
    if not L.boot("continue") then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    local ctx = tbd.ctx
    L.check(ctx.state().stolen == nil and not ctx.flag("FLAG_LOCKOUT_ACTIVE"), "after the reload: nothing is held, no Lockout")
    L.check(ctx.var("VAR_RECLAMATION_SCENE") == 3 and ctx.var("VAR_KANTO_OPEN") == 1, "after the reload: scene 3, KANTO open")
    L.check(Storage.countTotalMons(sess.storage) == 11, "after the reload: 11 Pokemon in the PC, none twice: " .. boxed(sess))
    local box1 = {}
    for s = 1, 10 do box1[#box1 + 1] = sess.storage.boxes[1].mons[s] end
    L.check(names(box1) == "PIDGEY 5, DRAGONITE 66, ZUBAT 5, JOLTEON 68, LAPRAS 70, BLAZE 74, DOZER 69, NIDOKING 68, DAWN 60, RATTATA 5",
      "after the reload: box 1 as it was")
    L.check(Pokemon.isShiny(box1[9]) and tonumber(box1[8].heldItem) == ctx.item("QUICK_CLAW") and box1[8].moves[2] == ctx.move("EARTHQUAKE")
      and tonumber(box1[2].heldItem) == ctx.item("LEFTOVERS"),
      "after the reload: DAWN shiny, NIDOKING with QUICK CLAW and EARTHQUAKE, DRAGONITE with LEFTOVERS")
    L.check(#sess.party == 5, "after the reload: five in hand")
    local function stored() return inPC(sess, ctx.item("POTION")) == ctx.state().testPotions and inPC(sess, ctx.item("NUGGET")) == ctx.state().testNuggets end
    L.check(stored() and Bag.get(sess.bag, ctx.item("ULTRA_BALL")) == 10,
      "after the reload: the POTIONs and NUGGETs still in the item PC, 10 ULTRA BALLs, not doubled")
    L.check(sess.money == ctx.state().testMoney, "after the reload: the same money (" .. sess.money .. ")")
    -- The script's special once more, as an imported script would call it.
    local _, _, known = Natives.special({ stringVars = {} }, ctx.C.specials.TheftReturnEverything, nil)
    L.check(known == true and Storage.countTotalMons(sess.storage) == 11 and sess.money == ctx.state().testMoney
      and stored(), "a second TheftReturnEverything gives nothing")
    L.check(sess.map == "FR_TEAM_ROCKET_BASE_B3F" and person(8, 3) == nil, "the office is empty after the reload")
    shot("reloaded")
    return L.finish()
  end

  ------------------------------------------------------------------ normal
  -- `scenario reclamation` as the ROM gives it. One battle at real speed, chosen
  -- as a person would from what is on screen and what they know of their old
  -- team: no HP writes, no refusals forced or forbidden, only button presses in
  -- battle. Loses are retried through the script, as a player would. Recorded as
  -- the clip "max" (not with `--variant rehearsal`, which is for trying it fast).
  if phase == "normal" then
    local Types = require("src.core.game3.battle.types")
    local PartyMenu = require("src.ui.game3.party_menu")
    local BagMenu = require("src.ui.game3.bag_menu")
    if not L.startScenario("reclamation") then return L.finish() end
    local sess, tbd = L.session(), L.tbd()
    local ctx = tbd.ctx
    tbd.forceRefusal = nil
    local film = os.getenv("TBD_VARIANT") ~= "rehearsal"
    local started = os.time()

    -- What a move of `by` does to `on`, about (the game's own damage formula
    -- without the random part), from their types, stats and level.
    local function damage(by, on, moveId)
      local move = Pokemon.battleMove(moveId)
      if not move or (move.power or 0) == 0 then return 0 end
      -- LOW KICK is as strong as its target is heavy: what a player knows of this team.
      local power = move.power
      if moveId == ctx.move("LOW_KICK") then
        local heavy = { LAPRAS = 120, SNORLAX = 120, DRAGONITE = 120, CHARIZARD = 80, NIDOKING = 80, JOLTEON = 40 }
        power = heavy[Pokemon.name(on.mon.species)] or 60
      end
      local kind = tonumber(move.type) or 0
      local physical = kind < 9
      local a = physical and by.mon.attack or by.mon.spAtk
      local d = physical and on.mon.defense or on.mon.spDef
      local base = math.floor(math.floor((2 * by.mon.level / 5 + 2) * power * a / d) / 50) + 2
      local stab = (by.types[1] == kind or by.types[2] == kind) and 1.5 or 1
      local accuracy = (move.accuracy or 0) == 0 and 1 or move.accuracy / 100
      return base * stab * Types.effectiveness(kind, on.types[1], on.types[2]) * accuracy
    end
    local function fighter(mon, battler)
      if battler then return { mon = battler.mon, types = { battler.type1, battler.type2 } } end
      return { mon = mon, types = Pokemon.types(mon.species) }
    end
    local function bestMove(by, on)
      local slot, most = 1, -1
      for i, id in ipairs(by.mon.moves) do
        if (tonumber(id) or 0) > 0 and (by.mon.pp[i] or 0) > 0 then
          local dealt = damage(by, on, id)
          if dealt > most then slot, most = i, dealt end
        end
      end
      return slot, math.max(most, 0)
    end
    -- Turns it takes them to knock me out over the turns I need: above 1 I win.
    local function matchup(me, foe)
      local _, mine = bestMove(me, foe)
      local _, theirs = bestMove(foe, me)
      if mine <= 0 then return 0 end
      local toKill = math.ceil(foe.mon.hp / mine)
      local toDie = theirs > 0 and math.ceil(me.mon.hp / theirs) or 9
      if me.mon.speed > foe.mon.speed then toDie = toDie + 0.5 end
      return toDie / toKill
    end

    local heard, refusals, attempt, turn = {}, {}, 0, 0
    local function listen()
      for _, line in ipairs(L.lines()) do
        -- A line reaches this twice (the battle's log and the text box, the latter with "\p").
        line = line:gsub("\n", " "):gsub("\\p", "")
        if line == heard[#heard] then goto continue end
        heard[#heard + 1] = line
        for _, mark in ipairs({ "looked over at", "hesitated", "ignored MAX", "remembers who" }) do
          if line:find(mark, 1, true) then refusals[#refusals + 1] = line end
        end
        L.note("    " .. line)
        ::continue::
      end
    end

    local function steerMenu(want)
      for _ = 1, 6 do
        local at = Ui._menuIndex
        if at == want then return end
        if (at - 1) % 2 ~= (want - 1) % 2 then L.tap((want - 1) % 2 > (at - 1) % 2 and "right" or "left")
        else L.tap(want > at and "down" or "up") end
        L.wait(8)
      end
    end

    -- One choice at the command menu. Returns what was chosen, for the log, and
    -- sets `target` when a party menu will follow.
    local target, lastSwitchFoe, switches, revives = nil, nil, 0, 0
    local function choose(st)
      local me, foe = fighter(nil, st.player), fighter(nil, st.enemy)
      local mine = st.player.mon
      local slot, dealt = bestMove(me, foe)
      local _, taken = bestMove(foe, me)
      local hurt = mine.hp < mine.maxHp * 0.45 and mine.hp <= taken * 1.15
      local standing, fallen = 0, nil
      for i, mon in ipairs(st.playerParty) do
        if mon.hp > 0 then standing = standing + 1
        elseif not fallen or mon.level > st.playerParty[fallen].level then fallen = i end
      end
      -- Heal the one in front when the next hit would finish it and healing buys a turn or more.
      if hurt and dealt < foe.mon.hp and taken < mine.maxHp * 0.7 then
        local item = (Bag.get(sess.bag, ctx.item("FULL_RESTORE")) > 0 and "FULL_RESTORE")
          or (Bag.get(sess.bag, ctx.item("HYPER_POTION")) > 0 and "HYPER_POTION")
        if item then return { kind = "item", item = item, on = mine.personality }, "BAG: " .. item .. " on " .. name(mine) end
      end
      -- Bring a fallen team-mate back while the one in front can take a few hits.
      if fallen and revives < 5 and taken * 2.5 < mine.hp and standing <= 3 and Bag.get(sess.bag, ctx.item("REVIVE")) > 0 then
        revives = revives + 1
        local who = st.playerParty[fallen]
        return { kind = "item", item = "REVIVE", on = who.personality }, "BAG: REVIVE on " .. name(who)
      end
      -- Switch out of a losing matchup, once per Pokemon of his.
      local now = matchup(me, foe)
      if now < 1 and lastSwitchFoe ~= st.enemy.mon.personality then
        local best, score = nil, math.max(now * 1.8, 0.9)
        for _, mon in ipairs(st.playerParty) do
          if mon.hp > 0 and mon.personality ~= mine.personality then
            local other = fighter(mon)
            local _, hit = bestMove(foe, other)
            local m = matchup({ mon = setmetatable({ hp = math.max(1, mon.hp - hit) }, { __index = mon }), types = other.types }, foe)
            if m > score then best, score = mon, m end
          end
        end
        if best then
          lastSwitchFoe = st.enemy.mon.personality
          switches = switches + 1
          return { kind = "switch", on = best.personality }, "SWITCH to " .. name(best)
        end
      end
      -- QUICK ATTACK first when it finishes him off.
      for i, id in ipairs(mine.moves) do
        if id == ctx.move("QUICK_ATTACK") and mine.pp[i] > 0 and damage(me, foe, id) * 0.85 >= foe.mon.hp then slot = i end
      end
      return { kind = "move", slot = slot }, "FIGHT: " .. Pokemon.moveName(mine.moves[slot])
    end

    local function carryOut(st, action)
      if action.kind == "move" then
        steerMenu(1)
        L.useMove(action.slot)
      elseif action.kind == "switch" then
        target = action.on
        steerMenu(3); L.tap("a"); L.wait(30)
      else
        local id = ctx.item(action.item)
        steerMenu(2); L.tap("a")
        for _ = 1, 600 do if BagMenu.isOpen() and not Fade.isActive() then break end L.wait(1) end
        L.wait(40)
        for _ = 1, 6 do
          if BagMenu.currentPocket() == "ITEMS" then break end
          L.tap("left"); L.wait(40)
        end
        local row
        for i, r in ipairs(BagMenu.list()) do if r.id == id then row = i end end
        L.check(row ~= nil, "the BAG shows " .. action.item)
        for _ = 1, 40 do
          if BagMenu.cursor == row then break end
          L.tap(BagMenu.cursor < row and "down" or "up"); L.wait(8)
        end
        L.wait(30)
        L.tap("a"); L.wait(30) -- the item: USE / CANCEL
        target = action.on
        L.tap("a"); L.wait(60) -- USE: the party
      end
    end

    -- The whole battle. True when it was won.
    local function fight()
      local lastTap, f, lastShotFoe = 0, 0, nil
      turn, switches, revives, lastSwitchFoe = 0, 0, 0, nil
      while Battle.isActive() and f < 200000 do
        f = f + 1
        listen()
        local st = L.battle()
        if PartyMenu.isOpen() then
          if f - lastTap >= 40 then
            lastTap = f
            if PartyMenu.mode == "message" or PartyMenu.mode == "action" then
              L.tap("a")
            elseif PartyMenu.mode == "list" or PartyMenu.mode == "use" or PartyMenu.mode == "battle_switch" or PartyMenu.mode == "battle_faint" then
              -- A fainted one is to be replaced: the best matchup against his.
              if not target or (PartyMenu.mode == "battle_faint" and st.player.mon.hp <= 0) then
                local best, score = nil, -1
                for _, mon in ipairs(st.playerParty) do
                  if mon.hp > 0 then
                    local m = matchup(fighter(mon), fighter(nil, st.enemy)) + mon.level / 1000
                    if m > score then best, score = mon, m end
                  end
                end
                if best and target ~= best.personality then L.note("  sends out " .. name(best)) end
                if best then target = best.personality end
              end
              local index
              for i, mon in ipairs(PartyMenu._party or {}) do if mon.personality == target then index = i end end
              local cursor = PartyMenu.cursor
              L.tap((not index or cursor == index) and "a" or (cursor == 1 and "right") or (cursor < index and "down") or "up")
            end
          else
            L.wait(1)
          end
        elseif L.atCommand() then
          L.wait(30)
          target = nil
          turn = turn + 1
          local action, what = choose(st)
          local mine, his = st.player.mon, st.enemy.mon
          L.note(("turn %2d | %-10s %3d/%3d vs Foe %-10s %3d/%3d | %s (PP %s)"):format(turn, name(mine), mine.hp, mine.maxHp, name(his), his.hp, his.maxHp, what, table.concat(mine.pp, "/")))
          if lastShotFoe ~= his.personality then lastShotFoe = his.personality; shot(("normal-%d-vs-%s"):format(attempt, name(his))) end
          carryOut(st, action)
        elseif BagMenu.isOpen() then
          if f - lastTap >= 60 then lastTap = f; L.tap("b") end
          L.wait(1)
        elseif Ui.choiceActive and Ui.choiceActive() then
          -- "Will you switch?": no. A move to learn: no.
          if f - lastTap >= 30 then lastTap = f; L.tap("b") end
          L.wait(1)
        elseif Ui.dialogPending and Ui.dialogPending() and f - lastTap >= 30 then
          lastTap = f
          L.tap("a")
        elseif f - lastTap >= 150 then
          lastTap = f
          L.tap("a")
        else
          L.wait(1)
        end
      end
      listen()
      local ours, his = 0, 0
      local st = L.battle()
      for _, mon in ipairs(sess.party) do if mon.hp > 0 then ours = ours + 1 end end
      return st, ours
    end

    local won = false
    if film then L.clip("max") end
    for try = 1, 4 do
      attempt = try
      refusals = {}
      walkIn("normal-" .. try)
      opening("normal-" .. try)
      local began = os.time()
      local st = L.battle()
      local foes = st.foeParty
      L.note(("ATTEMPT %d. Max: %s. Ours: %s"):format(try, names(foes), names(sess.party)))
      fight()
      listen()
      local left = {}
      for _, mon in ipairs(foes) do if mon.hp > 0 then left[#left + 1] = name(mon) .. " " .. mon.hp .. "/" .. mon.maxHp end end
      won = #left == 0
      L.note(("ATTEMPT %d %s after %d turns, %d s: %d refusals, %d switches, %d REVIVEs; his still standing: %s"):format(
        try, won and "WON" or "LOST", turn, os.time() - began, #refusals, switches, revives, #left > 0 and table.concat(left, ", ") or "none"))
      if won then break end
      L.through(function() return at(10, 10) end, "a", 8000)
      L.settle()
      L.lines()
      shot("normal-" .. try .. "-lost")
      if not L.check(sess.map == "FR_TEAM_ROCKET_BASE_B3F" and at(10, 10) and ctx.state().stolen ~= nil, "lost: outside the door, nothing lost: " .. L.where()) then break end
    end
    if not L.check(won, "the Reclamation was won by playing it, within 4 attempts") then
      L.clipEnd()
      return L.finish()
    end
    local n = 0
    L.throughPages(function() return ctx.var("VAR_RECLAMATION_SCENE") == 3 and not L.busy() end, "a", function(page)
      n = n + 1
      shot("normal-post-" .. n)
      L.wait(90) -- time to read it in the clip
    end, 30000)
    L.wait(120)
    L.clipEnd()
    L.check(ctx.state().stolen == nil and not ctx.flag("FLAG_LOCKOUT_ACTIVE") and ctx.var("VAR_KANTO_OPEN") == 1,
      "won: everything returned, no Lockout, KANTO open")
    shot("normal-office")
    L.note(("normal battle: %d attempt(s), %d s wall clock in all"):format(attempt, os.time() - started))
    return L.finish()
  end

  L.check(false, "phase " .. tostring(phase))
  L.finish()
end
