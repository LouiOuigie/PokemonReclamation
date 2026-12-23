-- PROF. OAK's last battle (docs/oak-battle-plan.md): what the ROM hack does in C.
--   oak_battle.c   TrainOakParty (natures, abilities, EVs, MEW's sets in a rematch), OakHeldBackMon
--   oak_ai.c       his switch, his replacement and his move, ported function by function with the
--                  same names, numbers and integer arithmetic
--   battle_main.c  no "Will you switch?" offer, no BAG
--   battle_message.c  what he says when MEW comes out
--   battle_script_commands.c  ROAR cannot drag MEW out early; he sees each move as it is named
--   pokemon.c      GetBattleBGM: MUS_VS_OAK
-- The trainer, his team's species/levels/moves/items and the scene are the ROM's own.
return function(mod, ctx)
  local Battle = require("src.core.game3.battle")
  local State = require("src.core.game3.battle.state")
  local Engine = require("src.core.game3.battle.engine")
  local SwitchSeq = require("src.core.game3.battle.switch_seq")
  local BattleText = require("src.core.game3.battle.battle_text")
  local Adapter = require("src.core.game3.battle.adapter")
  local Types = require("src.core.game3.battle.types")
  local Moves = require("src.core.game3.battle.moves")
  local Trainers = require("src.core.game3.scripting.trainers")
  local Pokemon = require("src.core.game3.pokemon")
  local Rng = require("src.core.game3.rng")
  local C = ctx.C

  local OAK = assert(C.trainers.TRAINER_PKMN_PROF_OAK_LAST)
  local PARTY_SIZE = 6
  local MEW_SLOT = PARTY_SIZE -- the last of his party
  local MOVE_ROAR = assert(C.moves.MOVE_ROAR)
  local MOVE_STRUGGLE = assert(C.moves.MOVE_STRUGGLE)

  local function random() return Rng.Random() % 0x10000 end
  local function fighting(st) return st ~= nil and not st.wild and st.trainerId == OAK end

  ---------------------------------------------------------------- oak_battle.c

  local NATURE = { ADAMANT = 3, JOLLY = 13, MODEST = 15, MILD = 16, TIMID = 10, CALM = 20, CAREFUL = 23 }
  -- { nature, abilityNum, EVs }
  local function training(nature, ability, hp, atk, def, spe, spa, spd)
    return { nature = NATURE[nature], ability = ability,
      evs = { hp = hp, atk = atk, def = def, spe = spe, spa = spa, spd = spd } }
  end
  local TRAINING = {
    training("CALM", 0, 252, 0, 128, 0, 0, 128), -- BLASTOISE
    training("MILD", 0, 252, 0, 0, 128, 128, 0), -- DRAGONITE
    training("MODEST", 0, 252, 0, 4, 0, 252, 0), -- MAGNETON
    training("ADAMANT", 0, 128, 252, 0, 128, 0, 0), -- METAGROSS
    training("CAREFUL", 1, 128, 0, 252, 0, 0, 128), -- SNORLAX
    training("TIMID", 0, 252, 0, 0, 128, 128, 0), -- MEW
  }
  local function moveSet(names)
    local out = {}
    for name in names:gmatch("%S+") do out[#out + 1] = assert(C.moves["MOVE_" .. name], name) end
    return out
  end
  -- In a rematch nobody can be sure what MEW knows. The first is the one of the first battle.
  local MEW_SETS = {
    { training("TIMID", 0, 252, 0, 0, 128, 128, 0), moveSet("PSYCHIC THUNDERBOLT THUNDER_WAVE SOFT_BOILED") },
    { training("TIMID", 0, 252, 0, 0, 128, 128, 0), moveSet("CALM_MIND PSYCHIC ICE_BEAM SOFT_BOILED") },
    { training("JOLLY", 0, 252, 128, 0, 128, 0, 0), moveSet("SWORDS_DANCE EARTHQUAKE SHADOW_BALL SOFT_BOILED") },
  }

  -- TrainMon: the same Pokemon with the nature, ability and EVs given (both follow the personality).
  local function trainMon(mon, how, moves)
    local personality = assert(mon.personality, "a trainer's Pokemon without a personality")
    while personality % 25 ~= how.nature or personality % 2 ~= how.ability do personality = personality + 1 end
    mon.personality = personality
    mon.evs = {}
    for k, v in pairs(how.evs) do mon.evs[k] = v end
    if moves then
      mon.moves = {}
      for i, m in ipairs(moves) do mon.moves[i] = m end
    end
  end

  local Oak = {}
  ctx.exports.Oak = Oak

  local foeFromId = Trainers.foeFromId
  function Trainers.foeFromId(trainerId)
    local foe = foeFromId(trainerId)
    if not foe or tonumber(trainerId) ~= OAK then return foe end
    assert(#foe.party == PARTY_SIZE, "OAK's party is not six")
    for i, mon in ipairs(foe.party) do trainMon(mon, TRAINING[i]) end
    if ctx.flag("FLAG_BEAT_OAK_LAST_BATTLE") then
      local set = MEW_SETS[random() % #MEW_SETS + 1]
      Oak.lastMewSet = set[2]
      trainMon(foe.party[MEW_SLOT], set[1], set[2])
    end
    -- the lead's fields are copied beside the party
    for _, key in ipairs({ "personality", "evs", "moves" }) do foe[key] = foe.party[1][key] end
    return foe
  end

  ---------------------------------------------------------------- oak_ai.c: what OAK knows

  local GUESSED_POWER, GUESS_ODDS, HP_BAR_PIXELS, KNOCKOUT_BONUS = 80, 60, 48, 50
  local STATUS_TRIES, TWO_HITS, SWITCH_MARGIN, SWITCH_ODDS, STALL_TURNS = 2, 85, 20, 65, 4
  local MOVE_MARGIN, BEST_MOVE_ODDS, TRUST_AT_FIRST, FLEE_AT_FIRST, FLEE_BELIEVED = 8, 70, 90, 30, 50
  local FREE_TURN, HIT_ON_NEWCOMER, SWITCH_REST, SWITCH_AGAIN_COST = 60, 20, 2, 40

  -- constants/abilities.h and battle_move_effects.h
  local ABILITY = { NONE = 0, LIMBER = 7, VOLT_ABSORB = 10, WATER_ABSORB = 11, FLASH_FIRE = 18,
    LEVITATE = 26, THICK_FAT = 47 }
  local EFFECT = { ROAR = 28, RESTORE_HP = 32, TOXIC = 33, REST = 37, ATTACK_UP_2 = 50, SPEED_UP_2 = 52,
    REFLECT = 65, PARALYZE = 67, SLEEP_TALK = 97, PROTECT = 111, SOFTBOILED = 157, CALM_MIND = 211 }
  local TYPE = Types.ID

  -- C's division of signed numbers drops the fraction toward zero.
  local function div(a, b)
    local q = a / b
    if q < 0 then return math.ceil(q) end
    return math.floor(q)
  end

  local memory
  function Oak.forget()
    memory = { shown = { {}, {}, {}, {}, {}, {} }, statusTries = { 0, 0, 0, 0, 0, 0 }, sinceSwitch = 255,
      read = { playerMove = 0, fearedMove = 0, carried = 0, dodged = 0, fled = 0, stood = 0,
        stallTurns = 0, lowestBar = 0 } }
    Oak.memory = memory
  end
  Oak.forget()

  -- OakSawMove
  function Oak.sawMove(side, partyIndex, move)
    if side ~= "player" then
      memory.ownLastMove, memory.ownLastSlot = move, partyIndex
      return
    end
    memory.read.playerMove = move
    if move == MOVE_STRUGGLE then return end
    local shown = memory.shown[partyIndex]
    for i = 1, 4 do
      if shown[i] == move then return end
      if not shown[i] then
        shown[i] = move
        return
      end
    end
  end

  -- gStatStageRatios, stages -6 to 6
  local RATIO = {}
  for i, row in ipairs({ { 10, 40 }, { 10, 35 }, { 10, 30 }, { 10, 25 }, { 10, 20 }, { 10, 15 }, { 10, 10 },
    { 15, 10 }, { 20, 10 }, { 25, 10 }, { 30, 10 }, { 35, 10 }, { 40, 10 } }) do
    RATIO[i - 7] = row
  end
  local function staged(stat, stage)
    local r = RATIO[tonumber(stage) or 0]
    return math.floor(stat * r[1] / r[2])
  end

  local function statusOf(x)
    local s = x and x.status
    if not s or s == 0 or s == "" then return nil end
    return Adapter.normStatus(s)
  end

  local function scaledHp(hp, maxHp)
    local f = math.floor(hp * HP_BAR_PIXELS / maxHp)
    if f == 0 and hp > 0 then f = 1 end
    return f
  end

  -- The player's Pokemon in battle, as OAK sees it: species, level, HP bar, status, stages and the
  -- moves it has shown. Its stats are the species', raised like a trainer's own (IVs 15, no EVs),
  -- with the tenth the badges give.
  local function seePlayer(st)
    local b = st.player
    local base = Pokemon.stats(b.species)
    local level = tonumber(b.mon.level)
    local view = { species = b.species, level = level, types = { b.type1, b.type2 or b.type1 },
      status = statusOf(b) or statusOf(b.mon), stats = {}, moves = {}, ability = ABILITY.NONE, unseen = 4 }
    view.stats.hp = math.floor((2 * base.hp + 15) * level / 100) + level + 10
    for _, row in ipairs({ { "atk", "atk", "attack" }, { "def", "def", "defense" }, { "spe", "spe", "speed" },
      { "spa", "spa", "spAtk" }, { "spd", "spd", "spDef" } }) do
      local flat = math.floor((math.floor((2 * base[row[2]] + 15) * level / 100) + 5) * 110 / 100)
      view.stats[row[1]] = staged(flat, b.stages[row[3]])
    end
    view.hp = math.floor(view.stats.hp * scaledHp(tonumber(b.mon.hp) or 0, b.mon.maxHp) / HP_BAR_PIXELS)
    if view.hp == 0 then view.hp = 1 end
    local pair = Pokemon.abilities(b.species)
    if pair[2] == 0 or pair[2] == pair[1] then view.ability = pair[1] end
    local shown = memory.shown[b.partyIndex]
    for i = 1, 4 do
      if not shown[i] then break end
      view.moves[i] = shown[i]
      view.unseen = view.unseen - 1
    end
    return view
  end

  -- One of OAK's own, waiting in its ball.
  local function seeOwn(mon)
    local species = tonumber(mon.species)
    local types = Pokemon.types(species)
    local view = { species = species, level = tonumber(mon.level), types = { types[1], types[2] },
      ability = tonumber(mon.ability or mon.abilityId) or Pokemon.abilityId(species, mon.personality),
      status = statusOf(mon), hp = tonumber(mon.hp), moves = {}, unseen = 0,
      stats = { hp = mon.maxHp, atk = mon.attack, def = mon.defense, spe = mon.speed, spa = mon.spAtk, spd = mon.spDef } }
    for i = 1, 4 do view.moves[i] = tonumber(mon.moves[i]) end
    return view
  end

  -- His Pokemon in battle, with its raised and lowered stats.
  local function seeActive(b)
    local mon, stages = b.mon, b.stages
    local view = { species = b.species, level = tonumber(mon.level), types = { b.type1, b.type2 or b.type1 },
      ability = tonumber(b.ability) or ABILITY.NONE, status = statusOf(b) or statusOf(mon), hp = tonumber(mon.hp),
      moves = {}, unseen = 0, stats = { hp = mon.maxHp,
        atk = staged(mon.attack, stages.attack), def = staged(mon.defense, stages.defense),
        spe = staged(mon.speed, stages.speed), spa = staged(mon.spAtk, stages.spAtk),
        spd = staged(mon.spDef, stages.spDef) } }
    for i = 1, 4 do
      if (tonumber(mon.pp and mon.pp[i]) or 0) > 0 then view.moves[i] = tonumber(mon.moves[i]) end
    end
    return view
  end

  -- What an attack of this type and power does on average, in HP.
  local function damage(attacker, defender, type_, power, accuracy)
    if power <= 1 then return 0 end -- no attack, or one whose damage follows its own rule
    local physical = type_ < TYPE.MYSTERY
    local attack = physical and attacker.stats.atk or attacker.stats.spa
    if physical and attacker.status == "BRN" then attack = math.floor(attack / 2) end
    local d = math.floor(math.floor((math.floor(2 * attacker.level / 5) + 2) * power * attack
      / (physical and defender.stats.def or defender.stats.spd)) / 50) + 2
    if type_ == attacker.types[1] or type_ == attacker.types[2] then d = math.floor(d * 15 / 10) end
    local chart = Types.TABLE
    for i = 1, #chart, 3 do
      if chart[i] == type_ then
        if chart[i + 1] == defender.types[1]
          or (chart[i + 1] == defender.types[2] and defender.types[1] ~= defender.types[2]) then
          d = math.floor(d * chart[i + 2] / 10)
        end
      end
    end
    local ability = defender.ability
    if ability == ABILITY.THICK_FAT and (type_ == TYPE.FIRE or type_ == TYPE.ICE) then d = math.floor(d / 2) end
    if (ability == ABILITY.LEVITATE and type_ == TYPE.GROUND)
      or (ability == ABILITY.VOLT_ABSORB and type_ == TYPE.ELECTRIC)
      or (ability == ABILITY.WATER_ABSORB and type_ == TYPE.WATER)
      or (ability == ABILITY.FLASH_FIRE and type_ == TYPE.FIRE) then
      d = 0
    end
    if accuracy == 0 then accuracy = 100 end -- it cannot miss
    return math.floor(math.floor(math.floor(d * 37 / 40) * accuracy) / 100) -- the middle of the random spread
  end

  -- Attacks 1-4 are the moves; 5 and 6, while some are unseen, one of each of its own types at lower odds.
  local NUM_ATTACKS = 6
  local function attackDamage(attacker, defender, attack)
    local d = 0
    if attack <= 4 then
      local id = attacker.moves[attack]
      if id and id ~= 0 then
        local move = Moves.get(id)
        d = damage(attacker, defender, move.type, move.power or 0, move.accuracy or 0)
      end
    elseif attacker.unseen > 0 then
      d = math.floor(damage(attacker, defender, attacker.types[attack - 4], GUESSED_POWER, 100) * GUESS_ODDS / 100)
    end
    if attacker.status == "SLP" then d = math.floor(d / 3)
    elseif attacker.status == "PAR" then d = math.floor(d * 3 / 4) end
    return d
  end
  local function bestAttack(attacker, defender)
    local best = 1
    for i = 2, NUM_ATTACKS do
      if attackDamage(attacker, defender, i) > attackDamage(attacker, defender, best) then best = i end
    end
    return best
  end
  -- The most likely taken off the defender in one turn, in hundredths of its full HP.
  local function threatOf(attacker, defender)
    local d = attackDamage(attacker, defender, bestAttack(attacker, defender))
    return math.floor(math.min(d, defender.hp) * 100 / defender.stats.hp)
  end
  local function speed(view)
    if view.status == "PAR" then return math.floor(view.stats.spe / 4) end
    return view.stats.spe
  end

  -- How the two stand for a turn: what mine does minus what it takes.
  local function stand(mine, theirs)
    local dealt, taken = threatOf(mine, theirs), threatOf(theirs, mine)
    local knocksOut = dealt >= math.floor(theirs.hp * 95 / theirs.stats.hp)
    local isKnockedOut = taken >= math.floor(mine.hp * 95 / mine.stats.hp)
    local first = speed(mine) > speed(theirs)
    if knocksOut and (not isKnockedOut or first) then return dealt + KNOCKOUT_BONUS end
    if isKnockedOut then return (first and dealt or 0) - taken - KNOCKOUT_BONUS end
    knocksOut = dealt * 2 >= math.floor(theirs.hp * TWO_HITS / theirs.stats.hp)
    isKnockedOut = taken * 2 >= math.floor(mine.hp * TWO_HITS / mine.stats.hp)
    if isKnockedOut and not (knocksOut and first) then taken = taken + KNOCKOUT_BONUS / 2 end
    if knocksOut and not (isKnockedOut and not first) then dealt = dealt + KNOCKOUT_BONUS / 2 end
    return dealt - taken
  end

  -- How often, in percent, something has happened; `atFirst` counts as two more chances.
  local function odds(times, others, atFirst) return math.floor((times * 100 + atFirst * 2) / (times + others + 2)) end

  -- Once a turn, before he chooses: what did the player do last turn, and how do the two stand now?
  local function takeStock(st, active, theirs)
    local read = memory.read
    local turn = math.min(tonumber(st.turn) or 0, 255)
    local slot = st.player.partyIndex
    local bar = math.floor(theirs.hp * HP_BAR_PIXELS / theirs.stats.hp)
    if read.tookStock and read.turn == turn then return end
    local previous = read.tookStock and st.playerParty[read.playerSlot]
    local blewAway = memory.ownLastSlot == st.enemy.partyIndex and memory.ownLastMove == MOVE_ROAR
    if previous and read.turn + 1 == turn and (tonumber(previous.hp) or 0) ~= 0 and not blewAway then
      local switched = slot ~= read.playerSlot
      if read.threatened and (switched or read.playerMove ~= 0) then
        if not switched and (read.playerMove == read.fearedMove
            or (read.fearedMove == 0 and (Moves.get(read.playerMove).power or 0) > 1)) then
          read.carried = read.carried + 1
        else
          read.dodged = read.dodged + 1
        end
      end
      if read.threatening and switched then
        read.fled = read.fled + 1
      elseif read.threatening and read.playerMove ~= 0 then
        read.stood = read.stood + 1
      end
    end
    if not read.tookStock or slot ~= read.playerSlot or bar < read.lowestBar then
      read.lowestBar, read.stallTurns = bar, 0
    elseif read.stallTurns < 255 then
      read.stallTurns = read.stallTurns + 1
    end
    local standing = stand(active, theirs)
    local attack = bestAttack(theirs, active)
    read.fearedMove = attack <= 4 and theirs.moves[attack] or 0
    read.playerMove = 0
    read.threatened = standing < 0
    read.threatening = standing >= KNOCKOUT_BONUS
    read.playerSlot, read.turn, read.tookStock = slot, turn, true
  end

  ---------------------------------------------------------------- oak_ai.c: his choices

  -- HP of one of his, the battle's own figure for the one that is out.
  local function foeHp(st, i)
    local b = st.enemy
    local mon = b and b.partyIndex == i and b.mon or st.foeParty[i]
    return mon and tonumber(mon.hp) or 0
  end
  -- MEW waits until no other can battle: its slot, or nil when nothing is held back.
  function Oak.heldBack(st)
    if not fighting(st) then return nil end
    for i = 1, PARTY_SIZE - 1 do
      if st.foeParty[i] and foeHp(st, i) ~= 0 then return MEW_SLOT end
    end
    return nil
  end

  local function benched(st, i)
    return st.foeParty[i] ~= nil and foeHp(st, i) ~= 0 and i ~= st.enemy.partyIndex and i ~= Oak.heldBack(st)
  end

  -- Whether to call back the Pokemon in battle, and for whom (nil: stay).
  function Oak.chooseSwitch(st)
    local read = memory.read
    memory.sinceSwitch = math.min(memory.sinceSwitch + 1, 255)
    local theirs = seePlayer(st)
    local active = seeActive(st.enemy)
    takeStock(st, active, theirs)
    local stalled = read.stallTurns >= STALL_TURNS
    local bestValue = stand(active, theirs)
    if bestValue >= 0 and not stalled then return nil end -- he is not losing here
    if bestValue < 0 then
      local trust = odds(read.carried, read.dodged, TRUST_AT_FIRST)
      bestValue = div(bestValue * trust + threatOf(active, theirs) * (100 - trust), 100) + SWITCH_MARGIN
    end
    if memory.sinceSwitch <= SWITCH_REST then bestValue = bestValue + SWITCH_AGAIN_COST end
    local need, best = bestValue, nil
    local attack = bestAttack(theirs, active)
    for i = 1, PARTY_SIZE do
      if benched(st, i) then
        local mine = seeOwn(st.foeParty[i])
        local hit = attackDamage(theirs, mine, attack)
        if hit < mine.hp then -- it survives coming in
          mine.hp = mine.hp - hit
          local value = stand(mine, theirs) - math.floor(hit * 100 / mine.stats.hp)
          if value > bestValue then best, bestValue = i, value end
        end
      end
    end
    if best and not stalled and random() % 100 >= SWITCH_ODDS + bestValue - need then best = nil end
    if best then
      memory.sinceSwitch = 0
      read.stallTurns = 0
    end
    return best
  end

  -- Who comes in: the one that stands best against the player's Pokemon (nil: nobody but the held back).
  function Oak.chooseReplacement(st)
    local theirs = seePlayer(st)
    local best, bestValue
    for i = 1, PARTY_SIZE do
      if benched(st, i) then
        local value = stand(seeOwn(st.foeParty[i]), theirs)
        if not best or value > bestValue then best, bestValue = i, value end
      end
    end
    return best
  end

  local function hasType(view, type_) return view.types[1] == type_ or view.types[2] == type_ end
  local function livingBesides(party, slot)
    for i = 1, PARTY_SIZE do
      local mon = party[i]
      if i ~= slot and mon and not mon.isEgg and (tonumber(mon.hp) or 0) ~= 0 then return true end
    end
    return false
  end

  -- What a move that does no damage is worth this turn.
  local function supportValue(st, moveId, mine, theirs, attack, threat)
    local hp = math.floor(mine.hp * 100 / mine.stats.hp)
    local survives = threat < math.floor(hp * 95 / 100)
    local opponent, user = st.player, st.enemy
    local effect = Moves.get(moveId).effect
    local tries = memory.statusTries[opponent.partyIndex]
    if effect == EFFECT.TOXIC then
      if theirs.status or tries >= STATUS_TRIES or hasType(theirs, TYPE.POISON) or hasType(theirs, TYPE.STEEL) then return 0 end
      return attack < 25 and 45 or 25
    elseif effect == EFFECT.PARALYZE then
      if theirs.status or tries >= STATUS_TRIES or hasType(theirs, TYPE.GROUND) or theirs.ability == ABILITY.LIMBER
          or theirs.ability == ABILITY.VOLT_ABSORB then return 0 end
      return speed(theirs) > speed(mine) and 45 or 20
    elseif effect == EFFECT.PROTECT then
      if (user.expProtectStreak or 0) ~= 0 then return 0 end
      return (theirs.status == "PSN" or theirs.status == "TOX") and 30 or 5
    elseif effect == EFFECT.ROAR then
      local raised = 0
      for _, k in ipairs({ "attack", "defense", "speed", "spAtk", "spDef" }) do
        raised = raised + math.max(0, tonumber(opponent.stages[k]) or 0)
      end
      if not survives then return 0 end
      return livingBesides(st.playerParty, opponent.partyIndex) and raised * 25 or 0
    elseif effect == EFFECT.REFLECT then
      if (st.enemySide.expReflectTurns or 0) > 0 or not survives then return 0 end
      local i = bestAttack(theirs, mine)
      local type_ = i <= 4 and theirs.moves[i] and Moves.get(theirs.moves[i]).type or theirs.types[math.max(1, i - 4)]
      if type_ >= TYPE.MYSTERY then return 0 end
      return math.min(threat, 40)
    elseif effect == EFFECT.SPEED_UP_2 then
      if speed(theirs) <= speed(mine) or speed(theirs) >= speed(mine) * 2 or threat * 2 >= hp then return 0 end
      return 35
    elseif effect == EFFECT.ATTACK_UP_2 or effect == EFFECT.CALM_MIND then
      local stat = effect == EFFECT.CALM_MIND and "spAtk" or "attack"
      if (tonumber(user.stages[stat]) or 0) >= 2 or threat * 2 >= hp then return 0 end
      return 40
    elseif effect == EFFECT.SOFTBOILED or effect == EFFECT.RESTORE_HP then
      if hp > 55 or threat >= 50 or not survives then return 0 end
      return math.floor(math.min(50, 100 - hp) * 8 / 10)
    elseif effect == EFFECT.REST then
      if hp > 45 or threat >= 50 or not survives then return 0 end
      return math.floor((100 - hp) * 7 / 10)
    elseif effect == EFFECT.SLEEP_TALK then
      return mine.status == "SLP" and 40 or 0
    end
    return 0
  end

  -- What a move is worth on a turn the player spends calling its Pokemon back, in percent of FREE_TURN.
  local function freeTurnUse(st, moveId)
    local stages = st.enemy.stages
    local effect = Moves.get(moveId).effect
    if effect == EFFECT.SPEED_UP_2 then return (tonumber(stages.speed) or 0) < 2 and 100 or 0 end
    if effect == EFFECT.ATTACK_UP_2 then return (tonumber(stages.attack) or 0) < 2 and 100 or 0 end
    if effect == EFFECT.CALM_MIND then return (tonumber(stages.spAtk) or 0) < 2 and 100 or 0 end
    if effect == EFFECT.TOXIC or effect == EFFECT.PARALYZE then return 67 end
    return 0
  end

  -- The slot of the move worth most (nil when none may be used).
  function Oak.chooseMove(st)
    local read = memory.read
    local b = st.enemy
    local theirs = seePlayer(st)
    local mine = seeActive(b)
    local unusable = Engine.moveLimitations(b, Battle._adapter)
    local threat = threatOf(theirs, mine)
    takeStock(st, mine, theirs)
    local flight = 0
    if read.threatening and mine.status ~= "SLP" then
      for i = 1, PARTY_SIZE do -- somebody to call it back for? The row of balls shows it.
        local mon = st.playerParty[i]
        if i ~= read.playerSlot and mon and (tonumber(mon.hp) or 0) ~= 0 then
          flight = odds(read.fled, read.stood, FLEE_AT_FIRST)
        end
      end
      if flight < FLEE_BELIEVED then flight = 0 end
    end
    local dealt, attack = {}, 0
    for i = 1, 4 do
      dealt[i] = math.floor(math.min(attackDamage(mine, theirs, i), theirs.hp) * 100 / theirs.stats.hp)
      attack = math.max(attack, dealt[i])
    end
    local values, best, bestValue = {}, nil, -1
    for i = 1, 4 do
      local moveId = tonumber(b.mon.moves[i])
      values[i] = -1
      if moveId and moveId ~= 0 and not unusable[i] then
        local value
        if (Moves.get(moveId).power or 0) > 1 then
          value = dealt[i]
          if value >= math.floor(theirs.hp * 95 / theirs.stats.hp) then value = value + KNOCKOUT_BONUS end
          if mine.status == "SLP" then value = 0 end
          value = math.floor((value * (100 - flight) + HIT_ON_NEWCOMER * flight) / 100)
        else
          value = supportValue(st, moveId, mine, theirs, attack, threat)
          value = math.max(value, math.floor(math.floor(FREE_TURN * freeTurnUse(st, moveId) / 100) * flight / 100))
        end
        values[i] = value
        if value > bestValue then best, bestValue = i, value end
      end
    end
    if not best then return nil end
    -- moves about as good as the best: now and then one of those
    local close = {}
    for i = 1, 4 do
      if i ~= best and values[i] > 0 and values[i] + MOVE_MARGIN >= bestValue then close[#close + 1] = i end
    end
    if #close ~= 0 and random() % 100 >= BEST_MOVE_ODDS then best = close[random() % #close + 1] end
    Oak.lastValues = values
    local them = st.player.partyIndex
    local effect = Moves.get(b.mon.moves[best]).effect
    if theirs.status then
      memory.statusTries[them] = 0
    elseif effect == EFFECT.TOXIC or effect == EFFECT.PARALYZE then
      memory.statusTries[them] = memory.statusTries[them] + 1
    end
    return best
  end

  -- What a driver checks the port with.
  Oak.seePlayer, Oak.seeActive, Oak.seeOwn, Oak.stand, Oak.threat = seePlayer, seeActive, seeOwn, stand, threatOf

  ---------------------------------------------------------------- the battle's rules

  mod.events:on("battle.started", function()
    local st = Battle.getState()
    if not fighting(st) then return end
    Oak.forget()
    st.noBag = true -- battle_main.c: "Items can't be used now."
    Oak.log = {}
  end)

  mod.events:on("battle.move_used", function(e)
    local st = e and e.battle
    if not fighting(st) or not e.user then return end
    Oak.sawMove(e.side, e.user.partyIndex, tonumber(e.moveNum) or 0)
  end)

  mod.hooks:wrap("battle.style", function(next, st)
    if fighting(st) then return "set" end
    return next(st)
  end)

  -- ShouldSwitch: once the game has made sure that his Pokemon can leave, OAK decides for himself.
  mod.hooks:wrap("battle.enemy_switch_or_item", function(next, st)
    if not fighting(st) then return next(st) end
    local b = st.enemy
    if b.expTrapped or b.escapePrevention or (tonumber(b.expTrapTurns) or 0) > 0 or b.expIngrain then return false end
    local ad = Battle._adapter
    local foe = ad:abilityOf(st.player)
    if foe == "SHADOW_TAG" or foe == "ARENA_TRAP" then return false end
    local steel = b.type1 == TYPE.STEEL or b.type2 == TYPE.STEEL
    if steel and (foe == "MAGNET_PULL" or ad:abilityOf(b) == "MAGNET_PULL") then return false end
    local others = false
    for i = 1, PARTY_SIZE do others = others or benched(st, i) end
    if not others then return false end
    local slot = Oak.chooseSwitch(st)
    Oak.log[#Oak.log + 1] = { turn = st.turn, switch = slot }
    if not slot then return false end
    return { kind = "switch", index = slot }
  end)

  mod.hooks:wrap("battle.enemy_action", function(next, st, battlerId)
    local act = next(st, battlerId)
    if not fighting(st) or not act or act.kind ~= "move" or not act.slot then return act end
    local b = st.enemy
    if b.expLockedMove or b.expMustRecharge then return act end
    local slot = Oak.chooseMove(st)
    if not slot then return act end
    Oak.log[#Oak.log + 1] = { turn = st.turn, move = tonumber(b.mon.moves[slot]), values = Oak.lastValues }
    return { kind = "move", move = tonumber(b.mon.moves[slot]), slot = slot, user = "enemy", battler = act.battler }
  end)

  -- GetMostSuitableMonToSwitchInto
  local mostSuitable = Engine.mostSuitableMon
  function Engine.mostSuitableMon(st, adapter, side)
    if fighting(st) then
      local id = type(side) == "number" and side or State.idOf(side)
      if State.sideOf(id) == "enemy" then
        if st.monToSwitchInto and st.monToSwitchInto[id] then return st.monToSwitchInto[id] end
        return Oak.chooseReplacement(st)
      end
    end
    return mostSuitable(st, adapter, side)
  end

  -- Cmd_forcerandomswitch: MEW is not among those ROAR can drag out while another can battle.
  local candidates = Engine.switchCandidates
  function Engine.switchCandidates(st, side)
    local out = candidates(st, side)
    local enemy = side == "enemy" or (type(side) == "number" and State.sideOf(side) == "enemy")
    local held = enemy and Oak.heldBack(st)
    if held then
      for i = #out, 1, -1 do if out[i] == held then table.remove(out, i) end end
    end
    return out
  end

  -- sText_OakSentOutMew. The engine builds the send-out line in place, so the fill is marked and
  -- the line prefixed where it is put together.
  local fillFor = SwitchSeq.switchInFill
  function SwitchSeq.switchInFill(st, battler)
    local fill = fillFor(st, battler)
    if fighting(st) and battler.side == "enemy" and battler.partyIndex == MEW_SLOT then fill.tbdOakMew = true end
    return fill
  end
  local text = BattleText.get
  function BattleText.get(id, fill)
    local line = text(id, fill)
    if fill and fill.tbdOakMew and id == BattleText.SWITCHINMON then
      return "OAK: I have never shown this one\nto anybody.\\p" .. line
    end
    return line
  end

  local role = Trainers.getBattleMusicRole
  function Trainers.getBattleMusicRole(trainerId)
    if tonumber(trainerId) == OAK then return "tbdOak", assert(C.songs.MUS_VS_OAK) end
    return role(trainerId)
  end
end
