-- What every part of the mod shares: the game, the save's own state, the ROM
-- hack's constants by name, flags and variables, the script specials the hack
-- wrote in C, and a queue for staged scenes.
return function(mod)
  local Natives = require("src.core.game3.scripting.natives")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  local C = require("mods.pokemontbd.constants") -- written by tools/native.py from pokeTBD's headers

  local ctx = { C = C, exports = mod.exports }
  local game

  function ctx.game() return game end
  function ctx.session() return game and game.session end

  -- The mod's saved state: one table inside the save file (session.modData), so it
  -- is written and read back together with the party, the PC and the bag.
  function ctx.state()
    local s = mod.save:get("state")
    if not s then
      s = {}
      mod.save:set("state", s)
    end
    return s
  end

  -- Flags and variables by the ROM hack's own names (include/constants/flags.h, vars.h).
  local function id(kind, name)
    if type(name) == "number" then return name end
    return assert(C[kind][name], "unknown " .. kind .. " constant " .. tostring(name))
  end
  function ctx.flag(name) return Flags.getFlag(Space.store, nil, id("flags", name)) == true end
  function ctx.setFlag(name, on) Flags.setFlag(Space.store, nil, id("flags", name), on ~= false) end
  function ctx.var(name) return tonumber(Flags.getVar(Space.store, nil, id("vars", name))) or 0 end
  function ctx.setVar(name, value) Flags.setVar(Space.store, nil, id("vars", name), value) end
  function ctx.item(name) return id("items", "ITEM_" .. name) end
  function ctx.species(name) return id("species", "SPECIES_" .. name) end
  function ctx.move(name) return id("moves", "MOVE_" .. name) end

  -- A script special the ROM hack wrote in C (data/specials.inc), ported here.
  -- fn(script) may return a value: `specialvar` stores it in its variable.
  function ctx.special(name, fn)
    Natives.MOD_SPECIALS[name] = function(script, adapters)
      return false, fn(script, adapters)
    end
  end

  -- Run something on every frame of the field (cheap checks only).
  local everyFrame = {}
  function ctx.onFrame(fn) everyFrame[#everyFrame + 1] = fn end
  mod.hooks:wrap("input.step", function(next, g, dt)
    if g and g.session and g.phase == "field" then
      for _, fn in ipairs(everyFrame) do fn() end
    end
    return next(g, dt)
  end)

  mod.events:on("game.ready", function(e) game = e.game end)
  mod.exports.ctx = ctx
  return ctx
end
