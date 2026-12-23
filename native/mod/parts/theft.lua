-- The Theft, the Lockout and the Reclamation: game/src/theft.c and the C that
-- calls it. theft_rules.lua has the rules and the layout of the saved state; this
-- file gives the imported scripts their specials and gives Max his battle.
--   specials            TheftTakeEverything, TheftReturnEverything, BufferStolenPartyLead
--   overworld.c         what a loss costs during the Lockout
--   battle_main.c       Max fights with the Stolen Party (CreateNPCTrainerParty)
--   battle_util.c       the Stolen Party refuses him (IsMonDisobedient)
--   battle_ai_switch_items.c  he keeps the ace for last; a trainer's REVIVE
--   overworld.c         the Indigo Plateau as a FLY point of Johto's map
-- For tests: exports.Theft (the rules), exports.forceRefusal (true forces every
-- refusal roll, false forbids them, nil plays the source odds), exports.lastRefusal.
return function(mod, ctx)
  local Theft = require("mods.pokemontbd.theft_rules")
  local Compat = require("src.mods.Gen3Compat")
  local Pokemon = require("src.core.game3.pokemon")
  local Trainers = require("src.core.game3.scripting.trainers")
  local State = require("src.core.game3.battle.state")
  local Engine = require("src.core.game3.battle.engine")
  local AiItems = require("src.core.game3.battle.ai_items")
  local BattleItems = require("src.core.game3.battle.items")
  local BattleBridge = require("src.core.game3.battle_bridge")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local C = ctx.C
  local out = ctx.exports

  out.Theft = Theft
  out.forceRefusal = nil

  ---------------------------------------------------------------- the specials

  -- TheftTakeEverything. FLAG_SYS_PC_STORAGE_DISABLED (all 14 boxes sealed) has no
  -- counterpart: here the sealed Pokemon leave the PC, so no box is ever lost.
  local function take()
    Theft.takeEverything(ctx.session(), ctx.state())
    ctx.setFlag("FLAG_LOCKOUT_ACTIVE", true)
    ctx.setFlag("FLAG_SYS_POKEMON_GET", false) -- no Pokemon until the Johto starter
  end
  -- TheftReturnEverything.
  local function giveBack()
    ctx.setFlag("FLAG_LOCKOUT_ACTIVE", false)
    ctx.setFlag("FLAG_SYS_PC_STORAGE_DISABLED", false)
    local _, toPC, late = Theft.returnEverything(ctx.session(), ctx.state())
    return toPC, late
  end
  out.theftTake, out.theftReturn = take, giveBack

  ctx.special("TheftTakeEverything", function()
    take()
    out.history.taken(ctx.state().stolen.party)
  end)
  -- VAR_RESULT: TRUE if some items had to go to the item PC (the script says so).
  -- VAR_0x8004: how many Pokemon the PC had no room for (the script says that too).
  ctx.special("TheftReturnEverything", function(script)
    local stolen = ctx.state().stolen
    if stolen then out.history.homecoming(script, stolen.party) end
    local toPC, late = giveBack()
    Flags.setVar(Space.store, script, C.vars.VAR_RESULT, toPC and 1 or 0)
    Flags.setVar(Space.store, script, C.vars.VAR_0x8004, late)
  end)
  -- ShowPokemonStorageSystemPC: whoever the full PC kept waiting comes when it is opened.
  local BoxStorageUI = require("src.ui.game3.box_storage_ui")
  local show = BoxStorageUI.show
  function BoxStorageUI.show(...)
    if ctx.state().latecomers then Theft.returnLatecomers(ctx.session(), ctx.state()) end
    return show(...)
  end
  -- {STR_VAR_1} becomes the species of the Stolen Party's lead.
  ctx.special("BufferStolenPartyLead", function(script, adapters)
    local name = Pokemon.name(Theft.leadSpecies(ctx.state()) or C.species.SPECIES_DRAGONITE)
    if adapters and adapters.setStringVar then adapters.setStringVar(1, name) end
    if script and script.stringVars then script.stringVars[1] = name end
  end)

  ---------------------------------------------------------------- Max's party

  local WELL = C.trainers.TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL
  local RECLAMATION = C.trainers.TRAINER_EXECUTIVE_MAX_RECLAMATION
  local STATUS = "TBD_STOLEN"

  -- TrainerUsesStolenParty. His party in trainers.h is the stand-in for when
  -- nothing was stolen.
  local function usesStolenParty(trainerId)
    trainerId = tonumber(trainerId)
    return (trainerId == WELL or trainerId == RECLAMATION) and Theft.active(ctx.state())
  end

  mod.hooks:wrap("trainer.party", function(next, class, trainerId, party)
    if usesStolenParty(trainerId) then
      return Compat.partyNames(Theft.partyForMax(ctx.state(), tonumber(trainerId) == RECLAMATION))
    end
    return next(class, trainerId, party)
  end)

  local function reclamation(st) return st and st.tbdReclamation end
  local function standing(mon) return (tonumber(mon.hp) or 0) > 0 end

  local function markStolen(battler)
    if battler and battler.side == "enemy" then battler.modStatus, battler.modStatusState = STATUS, {} end
  end

  mod.events:on("battle.started", function(e)
    local st = e.battle
    if not usesStolenParty(e.trainerId) then return end
    -- The engine builds the lead from a short list of fields (battle_bridge.lua,
    -- LEAD_FIELDS) and so loses its original trainer, which shininess is read
    -- from. The rest of Max's party keeps them; give the lead the same.
    local lead, row = st.enemy.mon, st.foeParty[1]
    for _, key in ipairs({ "otId", "otSecretId", "otName", "friendship", "ability", "abilityId", "gender" }) do
      lead[key] = row[key]
    end
    if tonumber(e.trainerId) ~= RECLAMATION then return end
    st.tbdReclamation = Trainers.get(RECLAMATION)
    markStolen(st.enemy)
  end)
  mod.events:on("battle.battler_switched", function(e)
    if reclamation(e.battle) then markStolen(e.battler) end
  end)
  mod.events:on("battle.turn_started", function(e)
    if reclamation(e.battle) then markStolen(e.battle.enemy) end
  end)

  ---------------------------------------------------------------- the ace is kept for last

  -- StolenPartyHeldBackMon: at the Reclamation Max keeps the ace (last in his
  -- party) until every other Pokemon has fainted. The engine has no hook for the
  -- choice of the next Pokemon, so its function is wrapped.
  local mostSuitableMon = Engine.mostSuitableMon
  Engine.mostSuitableMon = function(st, adapter, side)
    local isEnemy = side == "enemy" or side == State.idOf("enemy")
    if not (reclamation(st) and isEnemy) then return mostSuitableMon(st, adapter, side) end
    local ace = st.foeParty[#st.foeParty]
    local others = false
    for i = 1, #st.foeParty - 1 do others = others or standing(st.foeParty[i]) end
    if not (others and standing(ace)) then return mostSuitableMon(st, adapter, side) end
    local hp = ace.hp
    ace.hp = 0 -- out of the running while the choice is made
    local ok, pick = pcall(mostSuitableMon, st, adapter, side)
    ace.hp = hp
    if not ok then error(pick, 0) end
    if pick == #st.foeParty or not pick or not standing(st.foeParty[pick]) then
      for i = 1, #st.foeParty - 1 do
        if standing(st.foeParty[i]) and st.foeParty[i] ~= st.enemy.mon then return i end
      end
    end
    return pick
  end

  ---------------------------------------------------------------- a trainer's REVIVE

  -- AI_ITEM_REVIVE (battle_ai_switch_items.c; FireRed's trainers cannot revive):
  -- the highest-level fainted Pokemon of the party comes back with half its HP.
  -- It is any trainer's rule; in trainers.h only Max at the Reclamation has one.
  local function isRevive(item)
    local effect = (tonumber(item) or 0) ~= 0 and AiItems.effect(item)
    return effect and bit.band(effect[5] or 0, 0x40) ~= 0 -- ITEM4_REVIVE
  end

  -- ShouldUseItem's test for the item in `slot` (1 to 4): like FireRed's other
  -- late items it waits until few enough of the trainer's Pokemon stand.
  local function reviveTarget(st, history, slot)
    local valid, best = 0, nil
    for i, mon in ipairs(st.foeParty) do
      if standing(mon) then
        valid = valid + 1
      elseif not best or mon.level > st.foeParty[best].level then
        best = i
      end
    end
    if slot > 1 and valid > (history.itemsNo - (slot - 1)) + 1 then return nil end
    return best
  end

  mod.hooks:wrap("battle.enemy_switch_or_item", function(next, st)
    local history = not st.wild and AiItems.history(st)
    local slot
    for i = 4, 1, -1 do if history and isRevive(history.items[i]) then slot = i end end
    if not slot then return next(st) end
    -- The engine reads a REVIVE as a healing item for the Pokemon in battle, so
    -- it is hidden from the engine's own choice. ShouldUseItem takes the first
    -- usable item in slot order: when the REVIVE is usable, so are hidden the
    -- items after it.
    local target = reviveTarget(st, history, slot)
    local hidden = {}
    for i = slot, 4 do
      if target or isRevive(history.items[i]) then hidden[i], history.items[i] = history.items[i], 0 end
    end
    local native = next(st)
    for i, item in pairs(hidden) do history.items[i] = item end
    if native or not target then return native end
    st.tbdReviveTarget = target
    return { kind = "item", item = history.items[slot] }
  end)

  -- The engine carries out a trainer's item on the Pokemon in battle; the REVIVE
  -- goes to one in the party instead (BattleScript_AIUseRevive, battle_main.c).
  local enemyUse = BattleItems.enemyUse
  BattleItems.enemyUse = function(st, adapter, act)
    if not (act and st.tbdReviveTarget and isRevive(act.item)) then return enemyUse(st, adapter, act) end
    local mon = st.foeParty[st.tbdReviveTarget]
    st.tbdReviveTarget = nil
    mon.hp = math.floor(mon.maxHp / 2)
    adapter:pushEvent({ kind = "item_use", battler = 1, side = "enemy", item = act.item, se = "SE_USE_ITEM" })
    adapter:sayText("STRINGID_TRAINER1USEDITEM", { scrActive = st.enemy, atk = st.enemy, lastItem = act.item })
    local name = (mon.nickname and mon.nickname ~= "") and mon.nickname or Pokemon.name(mon.species)
    adapter:say(("%s is back\non its feet!"):format(name)) -- sText_TrainerRevivedMon
    return true
  end

  ---------------------------------------------------------------- the refusals

  -- battle_message.c: {B_OPPONENT_MON1_NAME}, then {B_PLAYER_NAME} or {B_TRAINER1_NAME}.
  local REFUSAL_TEXT = {
    looks = { "%s looked over\nat %s…", "player" },         -- sText_StolenMonLooksAtPlayer
    wont = { "%s hesitated.\nIt won't attack %s!", "player" }, -- sText_StolenMonWontAttackPlayer
    ignores = { "%s ignored\n%s's order!", "trainer" },      -- sText_StolenMonIgnoresMax
    ace = { "%s remembers\nwho it fights for!" },            -- sText_StolenAceFightsForPlayer
  }

  -- BattleScript_StolenAceWithdrawn: Max calls the ace back and his AI sends
  -- another Pokemon, switching as BATON PASS does (without passing anything on).
  local function withdrawAce(st, adapter, max)
    local pick = Engine.mostSuitableMon(st, adapter, "enemy")
    local candidates = Engine.switchCandidates(st, "enemy")
    local slot = candidates[1]
    for _, c in ipairs(candidates) do if c == pick then slot = pick end end
    local nb = Engine.performSwitch(st, adapter, "enemy", slot, { reason = "baton_pass" })
    if not nb then return end
    -- STRINGID_SWITCHINMON: {B_TRAINER1_CLASS} {B_TRAINER1_NAME} sent out {B_BUFF1}!
    adapter:say(("%s %s sent\nout %s!"):format(max.className, max.name, State.displayName(nb)))
    Engine.switchInEffects(st, adapter, nb, { spikes = true })
  end

  -- IsMonDisobedient, for Max's side: each time a Pokemon of the Stolen Party is
  -- ordered to move it may refuse (StolenMonRefusesMax). A refusal spends the turn.
  mod.content.statuses:register(STATUS, {
    label = " ",
    hudLabel = "",
    beforeMove = function(battler, _, st)
      local max = reclamation(st)
      if not max or battler.side ~= "enemy" then return true end
      -- No roll while a move that takes several turns is under way (STATUS2_MULTIPLETURNS).
      if battler.expLockedMove then return true end
      local kind, withdrawn = Theft.refusal(st.foeParty, battler.partyIndex, out.forceRefusal)
      if not kind then return true end
      out.lastRefusal = kind
      local name = State.displayName(battler)
      local adapter = require("src.core.game3.battle")._adapter
      local line = REFUSAL_TEXT[kind]
      adapter:say(line[1]:format(name, line[2] == "trainer" and max.name or st.playerName or ctx.session().name))
      local memory = out.history.refusalLine(battler.mon)
      if memory then adapter:say(memory) end
      if withdrawn then
        adapter:say(("%s: Useless!\nGet back here, %s!"):format(max.name, name)) -- sText_MaxWithdrawsAce
        withdrawAce(st, adapter, max)
      end
      return false
    end,
  })

  ---------------------------------------------------------------- the Lockout outside scripts

  -- overworld.c, CountBadgesForOverworldWhiteOutLossCalculation: during the
  -- Lockout a loss is priced by the Johto badges won so far, not the Kanto ones.
  -- The engine counts FireRed's badge flags, so the Lockout's sum is made here:
  -- highest level x 4 x sWhiteOutMoneyLossMultipliers[badges].
  local LOSS_MULTIPLIERS = { [0] = 2, 4, 6, 9, 12, 16, 20, 25, 30 }
  local moneyLoss = BattleBridge.calcMoneyLossFrlg
  BattleBridge.calcMoneyLossFrlg = function(session, hostSave)
    if not ctx.flag("FLAG_LOCKOUT_ACTIVE") then return moneyLoss(session, hostSave) end
    local top, badges = 1, 0
    for _, mon in ipairs(session.party) do
      if not Pokemon.isEgg(mon) then top = math.max(top, tonumber(mon.level) or 1) end
    end
    for i = 0, 7 do
      if ctx.flag(C.flags.FLAG_JOHTO_BADGE01_GET + i) then badges = badges + 1 end
    end
    return top * 4 * LOSS_MULTIPLIERS[badges]
  end

  -- overworld.c, SetJohtoTownVisited: the Indigo Plateau, reached from Johto
  -- during the Lockout, becomes a FLY point of Johto's map (ADR 0011).
  mod.events:on("map.entered", function(e)
    local plateau = ctx.game().data.maps.FR_INDIGO_PLATEAU_EXTERIOR
    if e.map and plateau and e.map.regionMapSectionId == plateau.regionMapSectionId
      and ctx.flag("FLAG_LOCKOUT_ACTIVE") then
      ctx.setFlag("FLAG_WORLD_MAP_INDIGO_PLATEAU_JOHTO", true)
    end
  end)
end
