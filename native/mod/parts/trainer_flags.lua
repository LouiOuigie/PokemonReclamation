-- Defeated flags of the trainers the ROM hack added (battle_setup.c:
-- HasTrainerBeenFought, SetTrainerFlag, ClearTrainerFlag; ADR 0003).
-- FireRed keeps one event flag per trainer from TRAINER_FLAGS_START, 768 of them,
-- and the system flags follow directly. The ROM hack has more trainers and keeps
-- the defeats of trainer 768 and up in its own bit array in the save
-- (SaveBlock1.extraTrainerFlags). The engine knows only FireRed's rule, under
-- which trainer 800 is FLAG_BADGE01_GET and trainer 808 FLAG_SYS_POKEMON_GET:
-- beating one would hand out a Kanto badge, and a Champion's save would have
-- them all beaten. Here those trainers get flags of their own, above every
-- flag the game uses (and below the special flags at 0x4000).
return function(_, ctx)
  local Flags = require("src.core.game3.scripting.flags")
  local MAX_TRAINERS_COUNT = ctx.C.trainers.MAX_TRAINERS_COUNT
  local EXTRA_TRAINER_FLAGS_START = 0x1000

  local trainerFlagId = Flags.trainerFlagId
  Flags.trainerFlagId = function(trainerId)
    local id = tonumber(trainerId) or 0
    if id >= MAX_TRAINERS_COUNT then return EXTRA_TRAINER_FLAGS_START + (id - MAX_TRAINERS_COUNT) end
    return trainerFlagId(trainerId)
  end
end
