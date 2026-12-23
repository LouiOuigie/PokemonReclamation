-- scene: oak-battle (PROF. OAK's last battle, game/src/oak_battle.c and oak_ai.c)
-- Starts: scenario oak (in front of OAK in his LAB, POKeMON MASTER, a team at level 95).
--   decline: the invitation, the question, NO (what OAK would have said anyway), asked again without
--            the invitation; NO.
--   lose:    YES, the battle (MUS_VS_OAK, no BAG, shortened to a loss), no white-out, healed.
--   full:    YES, one whole battle with no cheat to OAK: only the player's Pokemon in front is healed
--            to its own full HP and PP before each command. His switches, replacements, moves, MEW last with
--            his line. The win, his words, JIRACHI (party full, then given).
--   rematch: the question of the rematch, MEW with one of its three sets, shortened.
--   rules:   positions put to the ported AI, each answer reasoned from oak_ai.c in the comment, and
--            random positions written for comparison with the C (scratch harness, not part of the run).
-- Does not cover: what the music sounds like; CONTINUE after the win (flags are the engine's own save).
-- Run: tools/native.py run scene_oak_battle    pictures: tools/native.py sheet .tbd/native/scene_oak_battle
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_oak_battle")
  local Battle = require("src.core.game3.battle")
  local Ui = require("src.core.game3.battle.ui")
  local Anim = require("src.core.game3.battle.anim")
  local Audio = require("src.core.game3.audio")
  local Player = require("src.core.game3.player")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local Pokemon = require("src.core.game3.pokemon")
  local State = require("src.core.game3.battle.state")
  local Damage = require("src.core.game3.battle.damage")
  local Trainers = require("src.core.game3.scripting.trainers")

  if not L.startScenario("oak") then return L.finish() end
  local tbd = L.tbd()
  local ctx, Oak, C = tbd.ctx, tbd.Oak, tbd.ctx.C
  local OAK = C.trainers.TRAINER_PKMN_PROF_OAK_LAST

  local shots = 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%02d-%s.png"):format(shots, name))
  end
  local function song()
    local current = Audio.currentSong()
    return tonumber(type(current) == "table" and current.id or current) or 0
  end
  local function species(name) return C.species["SPECIES_" .. name] end

  local function talk()
    L.face("up")
    L.wait(10)
    L.tap("a")
    for _ = 1, 120 do if Message.isOpen() then break end L.wait(1) end
  end
  -- A through the talk until `stop`, a picture of every page.
  local function play(tag, stop, answer, midway)
    local lines = L.playScene(shot, tag, stop, nil, midway, answer)
    return lines
  end
  -- A through the talk up to the question, then wait for YES/NO without pressing.
  local function ask(tag, needle)
    local lines = play(tag, function()
      return Message.isOpen() and not Message.isTyping()
        and tostring(Message.currentPage() or ""):gsub("\n", " "):find(needle, 1, true) ~= nil
    end, "a", true)
    for _ = 1, 300 do if Choice.isOpen() then break end L.wait(1) end
    L.check(Choice.isOpen(), tag .. ": YES/NO is asked")
    return lines
  end

  ---------------------------------------------------------------- decline

  L.check(Player.cellX == 6 and Player.cellY == 4, "in front of OAK: " .. L.where())
  L.check(not ctx.flag("FLAG_BEAT_OAK_LAST_BATTLE"), "OAK has not been beaten")
  shot("lab")
  talk()
  local lines = ask("invitation", "Will you battle an old man")
  L.saidInOrder(lines, { "So it was you", "hear him from here", "You came to this room", "I have studied",
    "At the harbour I tested you", "Today I would like to be a TRAINER", "Will you battle an old man" }, "the invitation")
  L.wait(20)
  shot("yesno")
  L.tap("b") -- NO
  L.wait(20)
  lines = play("no", function() return true end)
  L.saidInOrder(lines, { "I'm not going anywhere" }, "what he says to NO")
  L.check(ctx.flag("FLAG_OAK_ASKED_FOR_LAST_BATTLE"), "the invitation was given")
  talk()
  lines = ask("again-ask", "Will you battle an old man")
  L.check(not L.said(lines, "So it was you"), "no second invitation")
  L.check(L.said(lines, "Will you battle an old man"), "the question again")
  L.tap("b")
  play("no2", function() return true end)

  ---------------------------------------------------------------- lose

  local function startBattle(tag)
    talk()
    ask(tag .. "-ask", "Will you battle an old man")
    L.wait(20)
    L.tap("a") -- YES
    L.wait(10)
    L.through(function() return Battle.isActive() end, "a", 3000, true)
    local st, pic = L.trainerOpening(2500)
    L.check(st ~= nil, tag .. ": the battle opened")
    if st then shot(tag .. "-opening") end
    return st
  end

  local before = ctx.session().money
  local st = startBattle("lose")
  if not st then return L.finish() end
  L.check(st.trainerId == OAK, "the trainer is PROF. OAK's last battle")
  L.check(song() == C.songs.MUS_VS_OAK, "his music: song " .. song())
  L.check(L.toCommand(), "the first command menu")
  st = Battle.getState()
  local names, levels = {}, {}
  for i, mon in ipairs(st.foeParty) do names[i], levels[i] = Pokemon.name(mon.species), mon.level end
  L.check(table.concat(names, ",") == "BLASTOISE,DRAGONITE,MAGNETON,METAGROSS,SNORLAX,MEW", "his team: " .. table.concat(names, ","))
  L.check(table.concat(levels, ",") == "94,95,96,96,97,100", "their levels: " .. table.concat(levels, ","))
  -- oak_battle.c sOakTraining, as CalculateMonStats makes them (IVs 31)
  local want = { { nature = 20, evs = { hp = 252, def = 128, spd = 128 } }, { nature = 16, evs = { hp = 252, spe = 128, spa = 128 } },
    { nature = 15, evs = { hp = 252, def = 4, spa = 252 } }, { nature = 3, evs = { hp = 128, atk = 252, spe = 128 } },
    { nature = 23, evs = { hp = 128, def = 252, spd = 128 } }, { nature = 10, evs = { hp = 252, spe = 128, spa = 128 } } }
  local good = true
  for i, mon in ipairs(st.foeParty) do
    local calc = Pokemon.calcStats(mon.species, mon.level, { hp = 31, atk = 31, def = 31, spe = 31, spa = 31, spd = 31 },
      want[i].evs, want[i].nature)
    if mon.maxHp ~= calc.maxHp or mon.attack ~= calc.attack or mon.spAtk ~= calc.spAtk or mon.speed ~= calc.speed
        or mon.defense ~= calc.defense or mon.spDef ~= calc.spDef then
      good = false
      L.note(("%s: hp %s/%s atk %s/%s def %s/%s"):format(names[i], mon.maxHp, calc.maxHp, mon.attack, calc.attack, mon.defense, calc.defense))
    end
  end
  L.check(good, "their natures and EVs are in their stats")
  for i, mon in ipairs(st.foeParty) do
    L.check(not Pokemon.isShiny(mon), ("%s is not shiny (personality %08x)"):format(names[i], mon.personality))
  end
  L.check(st.foeParty[3].ability == 42 and st.foeParty[5].ability == 47, "MAGNET PULL and THICK FAT")
  shot("lose-command")
  -- the BAG stays shut
  L.lines()
  L.tap("right")
  L.wait(4)
  L.tap("a")
  L.wait(40)
  shot("bag-refused")
  local refused = L.lines()
  L.check(L.said(refused, "Items can't be used now"), "no BAG in this battle")
  for _ = 1, 6 do if L.atCommand() then break end L.tap("a") L.wait(20) end
  L.check(L.atCommand(), "back at the command menu")
  L.tap("left")
  L.wait(4)
  L.loseBattle()
  L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 3000, true)
  shot("lost-words")
  lines = L.lines()
  L.check(L.said(lines, "Not quite yet"), "his words as he wins")
  lines = play("lost", function() return true end)
  L.check(Player.cellX == 6 and Player.cellY == 4 and ctx.session().map:find("OAKS_LAB") ~= nil, "no white-out: still in the LAB")
  L.check(not ctx.flag("FLAG_BEAT_OAK_LAST_BATTLE"), "not beaten")
  L.check(ctx.session().money == before, "no money lost")
  local healed = true
  for _, mon in ipairs(ctx.session().party) do if mon.hp ~= mon.maxHp then healed = false end end
  L.check(healed, "the team is healed")
  shot("after-loss")

  ---------------------------------------------------------------- full

  st = startBattle("full")
  if not st then return L.finish() end
  local said, turns, seen, faints = {}, 0, {}, 0
  local function collect() for _, line in ipairs(L.lines()) do said[#said + 1] = line end end
  local mewShot, firstSwitch = false, false
  local PartyMenu = require("src.ui.game3.party_menu")
  -- To the next command menu; after a faint of ours the next one that can battle is sent in.
  local function nextCommand()
    for f = 1, 30000 do
      if f % 4 == 0 then collect() end -- the battle's log goes with the battle
      if not mewShot and Message.isOpen() and not Message.isTyping()
          and tostring(Message.currentPage() or ""):find("shown this one", 1, true) then
        mewShot = true
        shot("mew-line")
      end
      if L.atCommand() then L.wait(10) return true end
      if not Battle.isActive() then return false end
      if PartyMenu.isOpen and PartyMenu.isOpen() then
        L.wait(30)
        L.tap("down") L.wait(10)
        L.tap("a") L.wait(20)
        L.tap("a") L.wait(30)
        faints = faints + 1
      elseif Ui.choiceActive and Ui.choiceActive() then
        L.tap("a") L.wait(16)
      elseif f % 20 == 0 then
        L.tap("a")
      else
        L.wait(1)
      end
    end
    L.shot("stuck-battle.png")
    return L.check(false, "the full battle reached a command menu")
  end
  for turn = 1, 250 do
    if not nextCommand() then break end
    collect()
    turns = turn
    st = Battle.getState()
    local foe = st.enemy
    if not seen[foe.partyIndex] then
      seen[foe.partyIndex] = turn
      shot(("full-turn%d-%s"):format(turn, Pokemon.name(foe.species):lower()))
    end
    if st.enemy.partyIndex == 6 then
      for i = 1, 5 do if st.foeParty[i].hp > 0 then L.check(false, "MEW came out while slot " .. i .. " could battle") end end
    end
    -- the player's Pokemon in front to its own full HP
    st.player.mon.hp = st.player.mon.maxHp
    local present = Anim.present("player")
    if present then present.displayHp = st.player.mon.maxHp end
    -- and its PP: a long battle would otherwise end in STRUGGLE
    for i = 1, 4 do st.player.mon.pp[i] = st.player.mon.maxPp and st.player.mon.maxPp[i] or 10 end
    -- the strongest move against this foe, by the game's own type chart
    local Types = require("src.core.game3.battle.types")
    local Moves = require("src.core.game3.battle.moves")
    local best, bestValue = 1, -1
    local barred = require("src.core.game3.battle.engine").moveLimitations(st.player, Battle._adapter)
    for i = 1, 4 do
      local id = st.player.mon.moves[i]
      if id and id ~= 0 and not barred[i] then
        local m = Moves.get(id)
        local v = m.power or 0
        v = Types.typeCalc(m.type, foe.type1, foe.type2, v) or v
        if m.type == st.player.type1 or m.type == st.player.type2 then v = v * 1.5 end
        if foe.ability == 26 and m.type == 4 then v = 0 end
        if v > bestValue then best, bestValue = i, v end
      end
    end
    local before = L.failures
    L.useMove(best)
    if L.failures > before and before < 3 then
      L.note(("cursor: mode %s menu %s move %s wanted %d turn %d"):format(tostring(Ui._mode), tostring(Ui._menuIndex),
        tostring(Ui._moveIndex), best, turn))
      shot("cursor")
    end
  end
  for i, line in ipairs(said) do if line:find("MEW", 1, true) then L.note("MEW line: " .. line:gsub("\n", " / ")) end end
  collect()
  L.note("the full battle: " .. turns .. " commands")
  for _, row in ipairs(Oak.log or {}) do
    if row.switch then L.note(("turn %s: OAK calls back for slot %d"):format(row.turn, row.switch)) end
  end
  L.note("OAK decided " .. #(Oak.log or {}) .. " times")
  local order = {}
  for slot, turn in pairs(seen) do order[#order + 1] = { turn, slot } end
  table.sort(order, function(a, b) return a[1] < b[1] end)
  local text = {}
  for _, row in ipairs(order) do text[#text + 1] = row[2] .. "@" .. row[1] end
  L.note("first appearance slot@turn: " .. table.concat(text, " "))
  L.check(order[#order] and order[#order][2] == 6, "MEW came last")
  L.check(L.said(said, "I have never shown this one"), "his words as MEW comes out")
  L.check(mewShot, "they were on screen")
  for _, line in ipairs(said) do
    if line:find("about to use", 1, true) or line:find("change POKéMON", 1, true) then
      L.check(false, "a switch offer: " .. line:gsub("\n", " "))
    end
  end
  L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 3000, true)
  shot("won-words")
  lines = play("won", function() return true end)
  for _, line in ipairs(lines) do said[#said + 1] = line end
  L.saidInOrder(said, { "Splendid. Simply splendid", "Fifty years of notes", "I used to ask what", "I want you to have this one",
    "thousand years", "nothing left to wish for", "nothing left for me to teach", "From one POKéMON MASTER" }, "after the win")
  L.check(ctx.flag("FLAG_BEAT_OAK_LAST_BATTLE"), "beaten")
  L.check(not ctx.flag("FLAG_GOT_JIRACHI_FROM_OAK") and #ctx.session().party == 6, "a full party: JIRACHI waits")
  shot("after-win")

  -- JIRACHI once there is room
  local party = ctx.session().party
  party[#party] = nil
  talk()
  lines = play("jirachi", function() return true end)
  L.saidInOrder(lines, { "I want you to have this one", "JIRACHI" }, "JIRACHI given")
  L.check(ctx.flag("FLAG_GOT_JIRACHI_FROM_OAK"), "the flag")
  local last = party[#party]
  L.check(#party == 6 and last.species == species("JIRACHI") and last.level == 70, "JIRACHI, level 70, joined")

  ---------------------------------------------------------------- rematch

  talk()
  lines = ask("rematch-ask", "test a new idea")
  L.saidInOrder(lines, { "I have been going over my notes", "test a new idea" }, "the rematch's question")
  L.tap("a")
  L.wait(10)
  L.through(function() return Battle.isActive() end, "a", 3000, true)
  st = L.trainerOpening(2500)
  L.check(st ~= nil, "the rematch opened")
  lines = L.lines()
  L.check(L.toCommand(), "rematch: a command menu")
  st = Battle.getState()
  local mew = st.foeParty[6]
  local set = {}
  for i = 1, 4 do set[i] = mew.moves[i] end
  local known = Oak.lastMewSet and table.concat(set, ",") == table.concat(Oak.lastMewSet, ",")
  L.check(known, "MEW has one of its sets: " .. table.concat(set, ","))
  L.winBattle()
  L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 3000, true)
  lines = play("rematch-won", function() return true end)
  L.check(L.said(lines, "Back to my notes"), "what he says after a rematch")

  ---------------------------------------------------------------- rules

  local IV31 = { hp = 31, atk = 31, def = 31, spe = 31, spa = 31, spd = 31 }
  local function mine(name, level, ...)
    local moves, pp = {}, {}
    for i, move in ipairs({ ... }) do moves[i], pp[i] = C.moves["MOVE_" .. move], 20 end
    local mon = { species = species(name), level = level, ivs = IV31, evs = {}, personality = 0, moves = moves, pp = pp }
    Pokemon.applyStats(mon)
    return mon
  end
  -- A position: OAK's six as the game builds them, the player's first in front.
  local function position(playerMons, active)
    local foeParty = {}
    for i, m in ipairs(Trainers.foeFromId(OAK).party) do
      local mon = { species = m.species, level = m.level, ivs = m.ivs, evs = m.evs, personality = m.personality,
        moves = { unpack(m.moves) }, pp = { 20, 20, 20, 20 } }
      Pokemon.applyStats(mon)
      foeParty[i] = mon
    end
    Oak.forget()
    return { trainerId = OAK, wild = false, turn = 1, playerParty = playerMons, foeParty = foeParty, enemySide = {},
      player = State.makeBattler(playerMons[1], "player", { partyIndex = 1 }),
      enemy = State.makeBattler(foeParty[active], "enemy", { partyIndex = active, id = 1 }) }
  end

  ctx.setFlag("FLAG_BEAT_OAK_LAST_BATTLE", false) -- MEW's first set from here
  -- 1. BLASTOISE has fainted to a level 95 TYPHLOSION that has shown FLAMETHROWER. Whom next?
  -- METAGROSS: its EARTHQUAKE (2x, 252 Attack EVs) takes all of TYPHLOSION's HP, and FLAMETHROWER
  -- (2x) takes 255 of METAGROSS's 320, under the 95 percent that counts as a knockout: its Stand is
  -- a knockout plus 50, though TYPHLOSION is faster. DRAGONITE's EARTHQUAKE takes less than all.
  local p = position({ mine("TYPHLOSION", 95, "FLAMETHROWER") }, 1)
  Oak.memory.shown[1] = { C.moves.MOVE_FLAMETHROWER }
  p.foeParty[1].hp, p.enemy.mon.hp = 0, 0
  L.check(Oak.chooseReplacement(p) == 4, "replacement against TYPHLOSION: METAGROSS (got " .. tostring(Oak.chooseReplacement(p)) .. ")")
  -- 2. MEW waits: with SNORLAX and MEW left it is SNORLAX; with MEW alone it is no longer held back.
  for i = 1, 4 do p.foeParty[i].hp = 0 end
  L.check(Oak.chooseReplacement(p) == 5, "MEW waits behind SNORLAX")
  p.foeParty[5].hp = 0
  L.check(Oak.heldBack(p) == nil and Oak.chooseReplacement(p) == 6, "alone, MEW comes")
  -- 3. BLASTOISE against that TYPHLOSION is not losing (SURF is 2x, FLAMETHROWER 1/2): the C returns
  -- before looking at the bench.
  p = position({ mine("TYPHLOSION", 95, "FLAMETHROWER") }, 1)
  L.check(Oak.chooseSwitch(p) == nil, "he keeps BLASTOISE in against TYPHLOSION")
  -- 4. and attacks with SURF: ICE BEAM is resisted, TOXIC is worth 25, PROTECT 5.
  L.check(Oak.chooseMove(p) == 1, "BLASTOISE uses SURF")
  -- 5. MAGNETON against a SWAMPERT that has shown EARTHQUAKE (4x): it cannot hurt it and is called back.
  p = position({ mine("SWAMPERT", 95, "EARTHQUAKE") }, 3)
  Oak.memory.shown[1] = { C.moves.MOVE_EARTHQUAKE }
  L.check(Oak.chooseSwitch(p) ~= nil, "MAGNETON leaves a SWAMPERT with EARTHQUAKE")
  -- 6. MEW at 40 percent against an UMBREON (PSYCHIC does nothing to it) whose SEISMIC TOSS has no
  -- power figure: SOFT BOILED is worth min(50, 100 - 40) * 8 / 10 = 40, more than THUNDERBOLT takes.
  p = position({ mine("UMBREON", 95, "SEISMIC_TOSS", "TOXIC", "PROTECT", "REST") }, 6)
  Oak.memory.shown[1] = { C.moves.MOVE_SEISMIC_TOSS, C.moves.MOVE_TOXIC, C.moves.MOVE_PROTECT, C.moves.MOVE_REST }
  p.enemy.mon.hp = math.ceil(p.enemy.mon.maxHp * 40 / 100)
  local slot = Oak.chooseMove(p)
  L.check(Oak.lastValues[4] == 40 and slot == 4, "MEW heals: values " .. table.concat(Oak.lastValues or {}, " "))

  ---------------------------------------------------------------- the same positions for the C
  -- cases.txt holds random battles, turn after turn, for game/src/oak_ai.c compiled on this
  -- computer; decisions.txt what the port chose. The two are compared outside this run.
  local cases = assert(io.open(os.getenv("POKEPORT_SHOT_DIR") .. "/cases.txt", "w"))
  local decided = assert(io.open(os.getenv("POKEPORT_SHOT_DIR") .. "/decisions.txt", "w"))
  local Moves = require("src.core.game3.battle.moves")
  local Rng = require("src.core.game3.rng")
  local realRandom = Rng.Random
  local seed, roll = 12345, 0
  local function rnd(n) seed = (seed * 1103515245 + 12345) % 0x80000000 return math.floor(seed / 65536) % n end
  Rng.Random = function() return roll end
  local function say(...) cases:write(table.concat({ ... }, " "), "\n") end
  local toldMove, toldSpecies = {}, {}
  local function tellMove(id)
    if toldMove[id] or id == 0 then return end
    toldMove[id] = true
    local m = Moves.get(id)
    say("MOVE", id, m.type, m.power or 0, m.accuracy or 0, m.effect)
  end
  local function tellSpecies(id)
    if toldSpecies[id] then return end
    toldSpecies[id] = true
    local b, t, a = Pokemon.stats(id), Pokemon.types(id), Pokemon.abilities(id)
    say("SPECIES", id, b.hp, b.atk, b.def, b.spe, b.spa, b.spd, t[1], t[2], a[1], a[2])
  end
  local BITS = { SLP = 1, PSN = 8, BRN = 16, FRZ = 32, PAR = 64, TOX = 128 }
  local STATUSES = { "SLP", "PSN", "BRN", "FRZ", "PAR", "TOX" }
  local SPECIES = { "TYPHLOSION", "FERALIGATR", "MEGANIUM", "AMPHAROS", "GYARADOS", "PILOSWINE", "SUDOWOODO", "NOCTOWL",
    "SWAMPERT", "BLISSEY", "GENGAR", "SNORLAX", "SALAMENCE", "METAGROSS", "SKARMORY", "UMBREON", "BRELOOM", "LANTURN",
    "FLYGON", "DUSCLOPS", "HERACROSS", "WEEZING", "VAPOREON", "JOLTEON", "ARCANINE", "PERSIAN", "RATTATA" }
  local POOL = {}
  for name in ([[FLAMETHROWER SURF ICE_BEAM THUNDERBOLT EARTHQUAKE PSYCHIC SHADOW_BALL BODY_SLAM DRAGON_CLAW METEOR_MASH
    TOXIC THUNDER_WAVE PROTECT ROAR REFLECT AGILITY SWORDS_DANCE CALM_MIND SOFT_BOILED RECOVER REST SLEEP_TALK
    SEISMIC_TOSS QUICK_ATTACK FOCUS_PUNCH SKY_UPPERCUT CRUNCH GIGA_DRAIN SLUDGE_BOMB AERIAL_ACE ROCK_SLIDE BRICK_BREAK]]):gmatch("%S+") do
    POOL[#POOL + 1] = assert(C.moves["MOVE_" .. name], name)
  end
  local KEYS = { "attack", "defense", "speed", "spAtk", "spDef" }
  local function fourMoves()
    local out = {}
    for i = 1, 4 do out[i] = POOL[rnd(#POOL) + 1] end
    return out
  end
  local function tellMon(side, i, mon)
    tellSpecies(mon.species)
    for _, m in ipairs(mon.moves) do tellMove(m) end
    say("MON", side, i - 1, mon.species, mon.level, mon.ability or Pokemon.abilityId(mon.species, mon.personality),
      BITS[mon.status] or 0, mon.hp, mon.maxHp, mon.attack, mon.defense, mon.speed, mon.spAtk, mon.spDef, unpack(mon.moves))
  end
  local function tellBattler(n, b)
    local mon, pp, stages = b.mon, {}, {}
    for i = 1, 4 do pp[i] = mon.pp[i] end
    for i, k in ipairs(KEYS) do stages[i] = b.stages[k] end
    say("BATTLER", n, b.partyIndex - 1, b.species, mon.level, b.type1, b.type2 or b.type1, b.ability or 0,
      BITS[b.status] or 0, mon.hp, mon.maxHp, mon.attack, mon.defense, mon.speed, mon.spAtk, mon.spDef,
      mon.moves[1], mon.moves[2], mon.moves[3], mon.moves[4], unpack((function()
        local rest = { pp[1], pp[2], pp[3], pp[4] }
        for i = 1, 5 do rest[#rest + 1] = stages[i] end
        return rest
      end)()))
  end
  local decisions = 0
  for _ = 1, 3000 do
    local player = {}
    for i = 1, 6 do
      local m = mine(SPECIES[rnd(#SPECIES) + 1], 70 + rnd(31))
      m.moves, m.pp = fourMoves(), { 20, 20, 20, 20 }
      player[i] = m
    end
    local p = position(player, rnd(6) + 1)
    say("RESET")
    local lead = 1
    for turn = 1, 8 do
      -- what changed since the last turn
      if turn == 1 or rnd(5) == 0 then
        lead = rnd(6) + 1
        p.player = State.makeBattler(player[lead], "player", { partyIndex = lead })
      end
      if turn > 1 and rnd(6) == 0 then
        local at = rnd(6) + 1
        p.enemy = State.makeBattler(p.foeParty[at], "enemy", { partyIndex = at, id = 1 })
      end
      for _, b in ipairs({ p.player, p.enemy }) do
        local mon = b.mon
        if turn == 1 or rnd(2) == 0 then mon.hp = 1 + rnd(mon.maxHp) end
        if rnd(8) == 0 then b.status = rnd(2) == 0 and STATUSES[rnd(#STATUSES) + 1] or nil; mon.status = b.status end
        if rnd(8) == 0 then b.stages[KEYS[rnd(5) + 1]] = rnd(9) - 3 end
      end
      if rnd(10) == 0 then p.enemy.mon.pp[rnd(4) + 1] = 0 end
      for _, party in ipairs({ player, p.foeParty }) do
        if rnd(6) == 0 then party[rnd(6) + 1].hp = 0 end
      end
      p.player.mon.hp, p.enemy.mon.hp = math.max(1, p.player.mon.hp), math.max(1, p.enemy.mon.hp)
      for i = 1, 6 do tellMon(0, i, player[i]) tellMon(1, i, p.foeParty[i]) end
      tellSpecies(p.player.species) tellSpecies(p.enemy.species)
      tellBattler(0, p.player) tellBattler(1, p.enemy)
      local reflect, protect = rnd(8) == 0 and 1 or 0, rnd(5) == 0 and 1 or 0
      local roared = turn > 1 and rnd(12) == 0
      p.turn = turn
      p.enemySide.expReflectTurns = reflect * 3
      p.enemy.expProtectStreak = protect
      Oak.sawMove("enemy", p.enemy.partyIndex, roared and C.moves.MOVE_ROAR or C.moves.MOVE_SURF)
      say("TURN", turn, reflect, protect, roared and C.moves.MOVE_ROAR or C.moves.MOVE_SURF)
      roll = rnd(3) == 0 and rnd(65536) or 0
      say("RAND", roll)
      if rnd(3) ~= 0 then
        local to = Oak.chooseSwitch(p)
        say("SWITCH") decided:write("switch ", to and to - 1 or 6, "\n")
        decisions = decisions + 1
      end
      local move = Oak.chooseMove(p)
      if move then
        say("CHOOSE") decided:write("move ", move - 1, "\n")
        decisions = decisions + 1
      end
      if rnd(3) == 0 then
        local to = Oak.chooseReplacement(p)
        say("REPL") decided:write("repl ", to and to - 1 or 6, "\n")
        decisions = decisions + 1
      end
      -- what the player then does
      local used = player[lead].moves[rnd(4) + 1]
      tellMove(used)
      Oak.sawMove("player", lead, used)
      say("SAW", 0, used)
    end
  end
  Rng.Random = realRandom
  ctx.setFlag("FLAG_BEAT_OAK_LAST_BATTLE", true)
  cases:close()
  decided:close()
  L.note(decisions .. " decisions written for the C")
  L.finish()
end
