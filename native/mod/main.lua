-- PokemonTBD on the native engine. The maps, scripts, text, trainers, tiles and
-- songs come from the ROM hack's own ROM (tools/native.py import); this mod
-- supplies what the ROM hack does in C. core.lua is what the parts share; each
-- file in parts/ is one area of the game's own code and loads by itself.
return function(mod)
  local ctx = require("mods.pokemontbd.core")(mod)
  for _, file in ipairs(mod:list("parts")) do -- sorted by name
    local name = file:match("^(.+)%.lua$")
    if name then require("mods.pokemontbd.parts." .. name)(mod, ctx) end
  end
end
