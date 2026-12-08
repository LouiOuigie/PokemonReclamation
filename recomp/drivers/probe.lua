-- The riskiest part first: does a nicknamed Pokemon saved on the FireRed runtime
-- survive a quit and reload, and reach the battle as an enemy trainer's Pokemon?
-- Phase "save": new game, a shiny nicknamed CHARIZARD with a held item, save, quit.
-- Phase "field" (a new process): continue, the Theft, battle Max, read the enemy battler.
-- Run: recomp/run.sh probe-save && recomp/run.sh probe-field
local U = require("tests.drivers.util")
local F = require("tests.drivers.em_fa_util")
local S = F.new("probe", os.getenv("POKEPORT_SHOT_DIR"))

return function(game)
  local Constants = require("src.core.game3.constants").of("firered")
  local Runtime = require("src.core.game3.runtime")
  local Party = require("src.core.game3.party")
  local Pokemon = require("src.core.game3.pokemon")
  local function const(kind, name) return Constants:require(kind, name) end

  for _ = 1, 900 do if game.phase == "boot" and game.boot then break end U.wait(1) end

  if os.getenv("TBD_PHASE") == "save" then
    game:_handleBootAction({ action = "new_game", name = "LOUIE", gender = 0 })
    U.wait(30)
    F.settle(game, 600)
    local session = Runtime.getSession()
    session.party = {}
    -- Shiny: the personality's halves XOR to the trainer ids (as DebugGiveMon does).
    local key = bit.bxor(session.trainerId, Pokemon.playerSecretId(session))
    local ok, _, mon = Party.giveMon(session, const("species", "SPECIES_CHARIZARD"), 74, "BLAZE",
      { fixedPersonality = key * 65536, heldItem = const("items", "ITEM_CHARCOAL") })
    S.check(ok, "gave BLAZE")
    mon.moves = { const("moves", "MOVE_FLAMETHROWER"), const("moves", "MOVE_DRAGON_CLAW"),
      const("moves", "MOVE_EARTHQUAKE"), const("moves", "MOVE_AERIAL_ACE") }
    mon.pp, mon.maxPp = { 15, 15, 10, 20 }, { 15, 15, 10, 20 }
    mon.evs = { hp = 85, atk = 85, def = 85, spe = 85, spa = 85, spd = 85 }
    Pokemon.applyStats(mon)
    mon.hp = 7 -- hurt, to see that Max fields a healed copy
    Party.giveMon(session, const("species", "SPECIES_PIDGEY"), 5)
    S.check(Pokemon.isShiny(mon), "BLAZE is shiny")
    print(("PROBE saved: maxHp=%d atk=%d personality=%d otId=%d sid=%s"):format(
      mon.maxHp, mon.attack, mon.personality, mon.otId, tostring(mon.otSecretId)))
    S.check(game:saveGame() ~= false, "saved")
    return S.finish()
  end

  game:_handleBootAction({ action = "continue" })
  for _ = 1, 4000 do if game.phase == "field" then break end U.wait(1) end
  S.check(game.phase == "field", "continued from the save")
  F.settle(game, 600)
  local session = Runtime.getSession()
  local tbd = game.mods.exports.pokemontbd
  local saved = session.party[1]
  S.check(saved.nickname == "BLAZE" and saved.hp == 7, "BLAZE came back from the save, still hurt")
  local want = { maxHp = saved.maxHp, attack = saved.attack, speed = saved.speed, spAtk = saved.spAtk }

  tbd.Theft.takeEverything(session, tbd.state())
  Party.giveMon(session, const("species", "SPECIES_TYPHLOSION"), 64)

  local Bridge = require("src.core.game3.battle_bridge")
  local Battle = require("src.core.game3.battle")
  local State = require("src.core.game3.battle.state")
  local Ui = require("src.core.game3.battle.ui")
  local Trainers = require("src.core.game3.scripting.trainers")
  local ok, err = Bridge.start(Runtime._mod, game, Trainers.foeFromId(tbd.MAX_TRAINER),
    { wild = false, trainerId = tbd.MAX_TRAINER, fade = false })
  S.check(ok == true, "battle with Max started " .. tostring(err or ""))
  local lastTap = 0
  for f = 1, 6000 do
    if Battle.isActive() and Battle._phase == "command" and Ui._mode == "menu" then break end
    if Ui.dialogPending and Ui.dialogPending() and f - lastTap >= 14 then
      lastTap = f
      U.tap(game, "a")
    else
      U.wait(1)
    end
  end
  local st = Battle.getState()
  -- The stolen party here is BLAZE and a PIDGEY; the ace goes last, so look it up.
  local blaze
  for _, m in ipairs(st.foeParty) do if m.nickname == "BLAZE" then blaze = m end end
  local lead = st.enemy.mon
  print(("PROBE lead: %s lv%d; party size %d"):format(State.displayName(st.enemy), lead.level, #st.foeParty))
  S.check(#st.foeParty == 2 and st.foeParty[2] == blaze, "Max has the two stolen Pokemon, the ace last")
  if blaze then
    for key, value in pairs(want) do
      S.check(blaze[key] == value, ("BLAZE %s %s (saved %s)"):format(key, tostring(blaze[key]), tostring(value)))
    end
    S.check(blaze.hp == blaze.maxHp, "BLAZE is healed: " .. tostring(blaze.hp))
    S.check(blaze.level == 74, "BLAZE level " .. tostring(blaze.level))
    S.check(tonumber(blaze.item) == const("items", "ITEM_CHARCOAL"), "BLAZE holds CHARCOAL: " .. tostring(blaze.item))
    S.check(blaze.moves[2] == const("moves", "MOVE_DRAGON_CLAW"), "BLAZE knows DRAGON CLAW")
    S.check(Pokemon.isShiny(blaze), "BLAZE is still shiny as Max's Pokemon")
    S.check(blaze.personality == saved.personality, "BLAZE personality kept")
    print("PROBE blaze otId=" .. tostring(blaze.otId) .. " ability=" .. tostring(blaze.ability)
      .. " (saved " .. tostring(saved.ability) .. ")")
  end
  U.wait(20)
  S.still(game, "probe_lead.png")
  S.finish()
end
