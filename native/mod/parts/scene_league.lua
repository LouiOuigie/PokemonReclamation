-- The Johto League (ADR 0009): what game does for it in C.
--   battle_setup.c GetTrainerBattleTransition   the Elite Four's mugshot transitions for WILL,
--     ANDREW, DORI and KAREN (LORELEI's, BRUNO's, AGATHA's and LANCE's); SILVER, a CHAMPION, has BLUE's
--   battle_transition.c Mugshots_CreateTrainerPics   with their own portraits
--   field_specials.c InChampionsRoom            the Champion's room lighting on the Johto map
--   post_battle_event_funcs.c EnterHallOfFame   CONTINUE after the Johto Hall of Fame starts at
--     the Plateau, not in Pallet Town
--   hall_of_fame.c                              no credits after the Johto Hall of Fame: the
--     player comes to in the Plateau's Pokemon Center at 4,4
--   data/scripts/hall_of_fame.inc               SILVER's trainer flags are reset with the Elite Four
return function(mod, ctx)
  local BattleTransition = require("src.core.game3.battle_transition")
  local Trainers = require("src.core.game3.scripting.trainers")
  local LeagueLighting = require("src.core.game3.league_lighting")
  local Natives = require("src.core.game3.scripting.natives")
  local HallOfFame = require("src.ui.game3.hall_of_fame")
  local Field = require("src.core.game3.field")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local C = ctx.C
  local T = C.trainers

  local HALL_OF_FAME = "FR_JOHTO_LEAGUE_HALL_OF_FAME"
  local League = {}
  ctx.exports.League = League

  ---------------------------------------------------------------- the battle's opening

  local function johtoLeague(trainerId)
    trainerId = tonumber(trainerId) or 0
    return trainerId >= T.TRAINER_ELITE_FOUR_WILL and trainerId <= T.TRAINER_CHAMPION_SILVER_BLAZIKEN_REMATCH
  end
  local MUGSHOT = { -- trainer -> the Kanto member whose transition it borrows
    [T.TRAINER_ELITE_FOUR_WILL] = "LORELEI", [T.TRAINER_ELITE_FOUR_WILL_REMATCH] = "LORELEI",
    [T.TRAINER_ELITE_FOUR_ANDREW] = "BRUNO", [T.TRAINER_ELITE_FOUR_ANDREW_REMATCH] = "BRUNO",
    [T.TRAINER_ELITE_FOUR_DORI] = "AGATHA", [T.TRAINER_ELITE_FOUR_DORI_REMATCH] = "AGATHA",
    [T.TRAINER_ELITE_FOUR_KAREN] = "LANCE", [T.TRAINER_ELITE_FOUR_KAREN_REMATCH] = "LANCE",
  }
  local pickTrainer = BattleTransition.pickTrainer
  function BattleTransition.pickTrainer(opts)
    local borrowed = opts and not (opts.trainerTower or opts.eReader) and MUGSHOT[tonumber(opts.trainerId) or 0]
    if borrowed then return BattleTransition.ids().ID[borrowed] end
    return pickTrainer(opts)
  end
  local start = BattleTransition.start
  function BattleTransition.start(transitionId, opts, doneCb)
    if opts and johtoLeague(opts.trainerId) then
      local trainer = Trainers.get(opts.trainerId)
      opts.mugshotPic = trainer and tonumber(trainer.pic)
      League.lastMugshot = { trainer = opts.trainerId, transition = transitionId, pic = opts.mugshotPic }
    end
    return start(transitionId, opts, doneCb)
  end

  -- battle_message.c:2112: the CHAMPION class is called by the player's rival's name only with
  -- FireRed's rival portrait, so SILVER (and any other Champion of the hack) keeps their own.
  local info = Trainers.info
  function Trainers.info(trainerId, opts)
    local out = info(trainerId, opts)
    local rival = Trainers.get(T.TRAINER_CHAMPION_FIRST_SQUIRTLE)
    local t = out and Trainers.get(tonumber(trainerId))
    if t and rival and johtoLeague(trainerId) and tonumber(t.pic) ~= tonumber(rival.pic) then out.name = t.name end
    return out
  end

  LeagueLighting.CHAMPIONS_ROOMS.FR_JOHTO_LEAGUE_CHAMPIONS_ROOM = true

  ---------------------------------------------------------------- the Hall of Fame

  local function inJohtoHallOfFame()
    local session = ctx.session()
    return session and session.map == HALL_OF_FAME
  end

  -- SetContinueGameWarpToHealLocation(HEAL_LOCATION_INDIGO_PLATEAU): in front of the Plateau's door.
  local enterState = Natives.enterHallOfFameState
  function Natives.enterHallOfFameState(session, setFlag)
    enterState(session, setFlag)
    if session.map == HALL_OF_FAME then
      session.continueGameWarp = { map = "FR_INDIGO_PLATEAU_EXTERIOR", x = 11, y = 7 } -- src/data/heal_locations.h
    end
  end

  -- hall_of_fame.c:695: SetWarpDestination(MAP_INDIGO_PLATEAU_POKEMON_CENTER_1F, -1, 4, 4) instead
  -- of SetWarpsToRollCredits.
  local rollCredits = HallOfFame.setWarpsToRollCredits
  function HallOfFame.setWarpsToRollCredits()
    if not inJohtoHallOfFame() then return rollCredits() end
    local Map = require("src.core.game3.map")
    local Player = require("src.core.game3.player")
    local Fade = require("src.ui.game3.fade")
    Map.load(nil, ctx.game(), "FR_INDIGO_PLATEAU_POKEMON_CENTER_1F", { x = 4, y = 4, facing = "down" })
    if Player.setVisible then Player.setVisible(true) end
    Fade.begin(Fade.MODE.FROM_BLACK, 1, function() end)
    return true
  end

  -- EventScript_ResetEliteFour, as CB2_WhiteOut runs it: the engine clears FireRed's six
  -- Champion flags by number; the hack's script also clears SILVER's.
  local resetEliteFour = Field.resetEliteFour
  function Field.resetEliteFour()
    resetEliteFour()
    if not Space.store then return end
    for id = T.TRAINER_CHAMPION_SILVER_SWAMPERT, T.TRAINER_CHAMPION_SILVER_BLAZIKEN do
      Flags.setTrainerDefeated(Space.store, id, false)
    end
    for id = T.TRAINER_CHAMPION_SILVER_SWAMPERT_REMATCH, T.TRAINER_CHAMPION_SILVER_BLAZIKEN_REMATCH do
      Flags.setTrainerDefeated(Space.store, id, false)
    end
  end
end
