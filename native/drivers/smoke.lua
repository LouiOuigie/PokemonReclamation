-- The imported game with the mod: it boots, a new game reaches the field, and the
-- ROM hack's maps and constants are there. Run: tools/native.py run smoke
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/native/drivers/lib.lua")(game, "smoke")
  if not L.boot("new") then return L.finish() end
  local ctx = game.mods.exports.pokemontbd.ctx
  local maps = 0
  for _ in pairs(game.data.maps) do maps = maps + 1 end
  L.check(maps >= 600 and game.data.maps.FR_NEW_BARK_TOWN ~= nil, maps .. " maps, New Bark Town among them")
  L.check(L.session().map == "FR_PLAYERS_HOUSE_2F", "a new game starts in the player's room: " .. tostring(L.session().map))
  L.check(ctx.C.flags.FLAG_LOCKOUT_ACTIVE ~= nil and ctx.C.specials.TheftTakeEverything ~= nil, "the ROM hack's constants are loaded")
  L.check(ctx.flag("FLAG_LOCKOUT_ACTIVE") == false, "the Lockout flag reads false in a new game")
  L.shot("room.png")
  L.finish()
end
