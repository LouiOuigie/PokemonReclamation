-- Prints how the engine holds an existing map (FR_PALLET_TOWN, FR_ROUTE_1), as a
-- reference for the records recomp/export_maps.py writes. Run: recomp/run.sh dumpmap
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "dumpmap")
  if not L.boot("new") then return L.finish() end
  local function show(v, depth)
    if type(v) ~= "table" then return tostring(v) end
    if depth > 2 then return "{...}" end
    local parts, n = {}, 0
    for k, x in pairs(v) do
      n = n + 1
      if n > 14 then parts[#parts + 1] = "..." break end
      parts[#parts + 1] = tostring(k) .. "=" .. show(x, depth + 1)
    end
    return "{" .. table.concat(parts, ", ") .. "}"
  end
  for _, id in ipairs({ "FR_PALLET_TOWN", "FR_ROUTE_1" }) do
    local def = game.data.maps[id]
    for _, key in ipairs({ "pair", "tileset", "width", "height", "music", "mapType", "borderWidth", "borderHeight", "regionMapSectionId" }) do
      L.note(id .. " " .. key .. " = " .. show(def[key], 0))
    end
    for _, key in ipairs({ "warps", "objects", "connections", "bgEvents", "coordEvents", "border", "mapScripts" }) do
      local list = def[key] or {}
      L.note(id .. " " .. key .. " #" .. #list .. " first = " .. show(list[1], 0))
    end
  end
  local Space = require("src.core.game3.scripting.space")
  local ev = Space.bundle and Space.bundle.events and Space.bundle.events.FR_PALLET_TOWN
  for key, value in pairs(ev or {}) do L.note("bundle.events.FR_PALLET_TOWN " .. tostring(key) .. " = " .. show(type(value) == "table" and value[1] or value, 0)) end
  local text = Space.bundle and Space.bundle.text or {}
  local n = 0
  for key, value in pairs(text) do
    if tostring(key):find("PalletTown_Text_TownSign") or tostring(key):find("PalletTown_Text_OakLabSign") then L.note("text " .. key .. " = " .. show(value, 0)) end
    n = n + 1
  end
  local scripts = Space.bundle and Space.bundle.scripts or {}
  for key, value in pairs(scripts) do
    if tostring(key) == "PalletTown_EventScript_TownSign" or tostring(key) == "PalletTown_EventScript_FatMan" then L.note("script " .. key .. " = " .. show(value, 0)) end
  end
  local function deep(v, depth)
    if type(v) ~= "table" then return type(v) == "string" and ("%q"):format(v) or tostring(v) end
    if depth > 5 then return "{...}" end
    local parts = {}
    for k, x in pairs(v) do parts[#parts + 1] = tostring(k) .. "=" .. deep(x, depth + 1) end
    return "{" .. table.concat(parts, ", ") .. "}"
  end
  local pallet = game.data.maps.FR_PALLET_TOWN
  for _, key in ipairs({ pallet.objects[1].scriptKey, pallet.bgEvents[1].scriptKey, pallet.coordEvents[1].scriptKey }) do
    L.note("script rows " .. key .. " = " .. deep(scripts[key], 0))
  end
  for key, value in pairs(text) do L.note("a text entry " .. tostring(key) .. " = " .. deep(value, 0)) break end
  L.note("full object " .. deep(pallet.objects[1], 0))
  L.finish()
end
