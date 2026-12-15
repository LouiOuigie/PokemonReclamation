-- NewGameInitData runs EventScript_ResetAllMapFlags (data/event_scripts.s): the
-- flags that hide people and things until the story shows them. The engine has
-- FireRed's list built in, so the ones the ROM hack added were missing: MAX stood
-- in the ship's cabin before he walks in, the officer in ELM's lab from the start.
-- The list is read from the ROM hack's script by tools/native.py.
return function(mod, ctx)
  mod.hooks:wrap("save.new_game", function(next, session)
    session = next(session)
    for _, name in ipairs(ctx.C.new_game_flags) do session.flags[tostring(ctx.C.flags[name])] = true end
    return session
  end)
end
