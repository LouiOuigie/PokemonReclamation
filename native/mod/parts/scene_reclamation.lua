-- The Reclamation and the way home: what those scenes need beyond the ROM's own
-- scripts. The battle's rules are in theft.lua.
--   special HomecomingSave  the save before the homecoming's credits (CONTINUE at PALLET TOWN)
--   exports.lockoutJump()   for drivers: from just after the Theft to just before the
--                           Reclamation, keeping what was really stolen
return function(mod, ctx)
  local out = ctx.exports

  -- A driver that has played the real Theft cannot play all of Johto. This puts the
  -- game where the `reclamation` scenario start does (its flags, variables, Johto
  -- party, bag and place) while Max keeps what the Theft really took: the
  -- scenario's own steps run with the stolen goods set aside, and its Theft of the
  -- test team is thrown away.
  function out.lockoutJump()
    local session, state = ctx.session(), ctx.state()
    local stolen = assert(state.stolen, "nothing was stolen")
    assert(#session.party == 0, "lockoutJump is for the moment after the Theft, before the starter")
    state.stolen = nil
    local bicycles = require("src.core.game3.bag").get(session.bag, ctx.item("BICYCLE"))
    local missing = out.scenario("reclamation")
    -- The scenario adds a BICYCLE for its Theft to leave; the player kept their own.
    if bicycles > 0 then require("src.core.game3.bag").remove(session.bag, ctx.item("BICYCLE"), 1) end
    state.stolen = stolen
    return missing
  end

  ---------------------------------------------------------------- the way home

  -- HomecomingSave (post_battle_event_funcs.c): the homecoming's credits end in a
  -- reset, as FireRed's do after the Hall of Fame, so the game is saved first with
  -- CONTINUE set to start at PALLET TOWN's heal location, in front of the house
  -- (SetContinueGameWarpStatus, SetContinueGameWarpToHealLocation, TrySavingData).
  ctx.special("HomecomingSave", function()
    local session = ctx.session()
    local home = assert(require("src.core.game3.field").flyDestination("MAPSEC_PALLET_TOWN"), "no heal location for PALLET TOWN")
    session.specialSaveWarpFlags = bit.bor(tonumber(session.specialSaveWarpFlags) or 0, 0x01) -- CONTINUE_GAME_WARP
    session.continueGameWarp = { map = home.map, x = home.x, y = home.y }
    ctx.game():saveGame()
  end)
end
