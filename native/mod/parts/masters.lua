-- The Masters League's script functions: game/src/masters_league.c. NOT ported
-- here: its battle rules (Kanto trainers' grown-up teams, the Leaders' EVs,
-- LANCE's shiny RAYQUAZA, KAZ and TORU's teams by starter).
--   specials  OpenMastersLeague, SetPlayerArrivalPos, TrainerShouldExplainMastersLeague,
--             CountBeatenMastersLeaders, BufferMastersLeadersLeft
return function(mod, ctx)
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local Trainers = require("src.core.game3.scripting.trainers")
  local Player = require("src.core.game3.player")
  local TbdSymbols = require("src.import.gba.tbd_symbols")
  local C = ctx.C

  local function get(script, name) return tonumber(Flags.getVar(Space.store, script, C.vars[name])) or 0 end

  -- sKantoTrainerLevels (src/data/masters_league_levels.h), one byte per trainer
  -- id, read from the ROM itself: non-zero for a Kanto trainer who is powered up.
  local levels
  local function kantoLevel(trainerId)
    if not levels then
      local off = assert(TbdSymbols.off("sKantoTrainerLevels"), "no sKantoTrainerLevels in the ROM's symbols")
      levels = TbdSymbols.rom():sub(off + 1, off + TbdSymbols.span("sKantoTrainerLevels"))
    end
    return levels:byte((tonumber(trainerId) or 0) + 1) or 0
  end

  -- sMastersLeaders: GIOVANNI comes last.
  local LEADERS = {}
  for i, name in ipairs({ "BROCK", "MISTY", "LT_SURGE", "ERIKA", "KOGA", "SABRINA", "BLAINE", "GIOVANNI" }) do
    LEADERS[i] = assert(C.trainers["TRAINER_LEADER_" .. name .. "_MASTERS"], name)
  end
  local GIOVANNI = LEADERS[#LEADERS]
  local function beaten(id) return Flags.isTrainerDefeated(Space.store, id) end

  -- At the end of the summit: Kanto's trainers all want another battle.
  ctx.special("OpenMastersLeague", function(script)
    kantoLevel(0)
    for id = 0, #levels - 1 do
      if kantoLevel(id) ~= 0 then Flags.setTrainerDefeated(Space.store, id, false) end
    end
    Flags.setVar(Space.store, script, C.vars.VAR_MASTERS_LEAGUE, 2)
  end)

  -- In an OnTransition script: the player arrives at (VAR_0x8004, VAR_0x8005) instead.
  ctx.special("SetPlayerArrivalPos", function(script)
    Player.reset(get(script, "VAR_0x8004"), get(script, "VAR_0x8005"), Player.facing)
    Player.syncSavePosition(ctx.game())
  end)

  ctx.special("TrainerShouldExplainMastersLeague", function(script)
    return (get(script, "VAR_MASTERS_LEAGUE") == 2 and kantoLevel(script.trainerBattleOpponentA) ~= 0) and 1 or 0
  end)

  -- The explaining itself is in data/scripts/trainer_battle.inc, which the
  -- engine inlines: its hook is where the first powered-up trainer says it.
  mod.hooks:wrap("trainer.intro_lead", function(nextFn, trainerId)
    if ctx.var("VAR_MASTERS_LEAGUE") == 2 and kantoLevel(trainerId) ~= 0 then
      ctx.setVar("VAR_MASTERS_LEAGUE", 3)
      return assert(Space.vm:getText("Text_KantoHasBeenTraining"), "no Text_KantoHasBeenTraining")
    end
    return nextFn(trainerId)
  end)

  local function beatenLeaders()
    local n = 0
    for _, id in ipairs(LEADERS) do if beaten(id) then n = n + 1 end end
    return n
  end
  ctx.special("CountBeatenMastersLeaders", beatenLeaders)
  ctx.exports.beatenMastersLeaders = beatenLeaders -- parts/rematches.lua

  -- For LANCE: the names still to beat, three to a line, in gStringVar4; how many.
  ctx.special("BufferMastersLeadersLeft", function(script, adapters)
    local text, count = "", 0
    for _, id in ipairs(LEADERS) do
      if not beaten(id) and not (id == GIOVANNI and count ~= 0) then
        if count ~= 0 then text = text .. (count % 3 == 0 and ",\n" or ", ") end
        text = text .. assert(Trainers.info(id), "no trainer " .. id).name
        count = count + 1
      end
    end
    text = text .. "."
    if adapters and adapters.setStringVar then adapters.setStringVar(4, text) end
    script.stringVars = script.stringVars or {}
    script.stringVars[4] = text
    return count
  end)

  ctx.exports.kantoLevel = kantoLevel

  ---------------------------------------------------------------- Kanto's League, GOLD Champion

  local Natives = require("src.core.game3.scripting.natives")
  local HallOfFame = require("src.ui.game3.hall_of_fame")
  local Field = require("src.core.game3.field")
  local gold = C.trainers.TRAINER_CHAMPION_GOLD

  local function endsAtPlateau()
    return not ctx.flag("FLAG_TEMP_6") and ctx.var("VAR_MASTERS_LEAGUE") >= 2
  end

  -- CONTINUE starts in front of the Plateau's door, not in Pallet Town.
  local enterState = Natives.enterHallOfFameState
  function Natives.enterHallOfFameState(session, setFlag)
    enterState(session, setFlag)
    if endsAtPlateau() then
      session.continueGameWarp = { map = "FR_INDIGO_PLATEAU_EXTERIOR", x = 11, y = 7 }
    end
  end

  -- No credits: the player comes to in the Plateau's Pokemon Center.
  local rollCredits = HallOfFame.setWarpsToRollCredits
  function HallOfFame.setWarpsToRollCredits()
    if not endsAtPlateau() then return rollCredits() end
    local Map = require("src.core.game3.map")
    local Fade = require("src.ui.game3.fade")
    Map.load(nil, ctx.game(), "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", { x = 4, y = 4, facing = "down" })
    if Player.setVisible then Player.setVisible(true) end
    Fade.begin(Fade.MODE.FROM_BLACK, 1, function() end)
    return true
  end

  -- EventScript_ResetEliteFour clears GOLD the Champion too.
  local resetEliteFour = Field.resetEliteFour
  function Field.resetEliteFour()
    resetEliteFour()
    if Space.store then Flags.setTrainerDefeated(Space.store, gold, false) end
  end

  -- battle_message.c: only a Champion with FireRed's rival portrait takes the rival's name.
  local info = Trainers.info
  function Trainers.info(trainerId, opts)
    local out = info(trainerId, opts)
    if out and tonumber(trainerId) == gold then out.name = Trainers.get(gold).name end
    return out
  end
end
