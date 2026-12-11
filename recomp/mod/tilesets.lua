-- Tilesets of the ROM hack on the native engine. The engine has no mod tilesets for FireRed
-- (src/mods/Schemas.lua, `tilesets = false`): it knows a "pair" (a primary and a secondary
-- tileset) only by the files its importer baked from the ROM. This builds the same files at mod
-- load, with the importer's own functions, from the tilesets recomp/export_tiles.py wrote, keeps
-- them in memory, and answers the engine's cache reads for that pair from there. Nothing is
-- written to the imported game data.
--
--   Tilesets.install(mod, { tbd_pallet_outdoor = { primary = "general", secondary = "pallet_town",
--                                                  animFrom = "pallet_outdoor" } })
--
-- Call it before the mod registers a map with `pair = "tbd_pallet_outdoor"`.
--   primary, secondary  files in `dir` (default mods/pokemontbd/tilesets): NAME.bin. For a FireRed
--                       tileset use the engine's own name for it (src/import/gba/versions_frlg.lua,
--                       Versions.TILESETS): the engine looks some things up by that name.
--   animFrom            the stock pair whose water, sand and flower frames this pair borrows
--                       (they are whole metatiles keyed by metatile id, so they fit any pair that
--                       keeps FireRed's General tileset). A metatile the ROM hack added does not
--                       animate, even when it shows water.
--
-- Pair names: keep "outdoor" in the name of an outdoor pair (the engine keeps the bicycle and
-- allows FLY by that substring), keep the town's name in it ("pallet": door animations are matched
-- by it), and never use "__" (the engine splits Emerald pair names there).

local Tileset = require("src.import.gba.tileset")
local NativePack = require("src.import.gba.native_pack")
local Extract = require("src.import.gba.extract_island1")
local Versions = require("src.import.gba.versions")
local Interaction = require("src.core.game3.scripting.interaction_scripts")
local Encounters = require("src.core.game3.encounters")
local NativeTileset = require("src.core.game3.tileset_native")
local TilesetAnim = require("src.core.game3.tileset_anim")

local Tilesets = {
  pairs = {},   -- [pair] = { behaviors, encounterTypes, bundle, animFrom, seconds }
  files = {},   -- [cache path] = bytes: the baked files of every installed pair
}

local function nativeRoot() return Extract.NATIVE_ROOT or (Extract.CACHE_ROOT .. "/native") end

-- "<native root>/<pair>/<file>" -> the pair's record and the file's name, for our pairs only.
local function ours(rel)
  local root = nativeRoot() .. "/"
  if type(rel) ~= "string" or rel:sub(1, #root) ~= root then return nil end
  local pair, file = rel:sub(#root + 1):match("^([^/]+)/(.+)$")
  local entry = pair and Tilesets.pairs[pair]
  if entry then return entry, file end
end

-- Makes one of the engine's cache objects answer for our pairs. The engine holds several such
-- objects (and hands them to its loaders by reference), so each is changed in place.
local function serve(cache)
  if type(cache) ~= "table" or cache.tbdTilesets then return end
  cache.tbdTilesets = true
  local read, exists, write, workerSpec = cache.read, cache.exists, cache.write, cache.assetWorkerSpec
  local function borrowed(entry, file)
    return entry.animFrom and file:sub(1, 5) == "anim_" and (nativeRoot() .. "/" .. entry.animFrom .. "/" .. file)
  end
  function cache.read(self, rel)
    local entry, file = ours(rel)
    if not entry then return read(self, rel) end
    if Tilesets.files[rel] then return Tilesets.files[rel] end
    local other = borrowed(entry, file)
    return other and read(self, other) or nil
  end
  function cache.exists(self, rel)
    local entry, file = ours(rel)
    if not entry then return exists(self, rel) end
    if Tilesets.files[rel] then return true end
    local other = borrowed(entry, file)
    return other and exists(self, other) or false
  end
  -- The engine saves the coloured atlas it bakes from our files; keep that in memory too.
  function cache.write(self, rel, bytes)
    if not ours(rel) then return write(self, rel, bytes) end
    Tilesets.files[rel] = bytes
    return true
  end
  -- Its worker thread reads files from disk, where ours are not: no worker for our pairs, so the
  -- engine prepares them on the main thread when a map first needs them.
  function cache.assetWorkerSpec(self, root, kind, key)
    if kind == "pair" and Tilesets.pairs[key] then return nil end
    return workerSpec and workerSpec(self, root, kind, key)
  end
end

-- The two tileset files as one stand-in for a ROM, with the importer's description of where
-- each part is (Versions.TILESETS has the same fields for the real ROM).
local function standIn(dir, primary, secondary)
  local data, tilesets = "", {}
  for role, name in pairs({ primary = primary, secondary = secondary }) do
    local path = dir .. "/" .. name .. ".bin"
    local bytes = assert(love.filesystem.read(path), "no tileset file " .. path .. " (run recomp/export_tiles.py)")
    assert(bytes:sub(1, 4) == "TBDT", path)
    local function u32(at) local a, b, c, d = bytes:byte(at, at + 3); return a + b * 256 + c * 65536 + d * 16777216 end
    local tileBytes, metatileBytes, attrBytes = u32(5), u32(9), u32(13)
    local at = #data + 16
    tilesets[role] = { compressed = false, tiles = at, tiles_bytes = tileBytes,
      palettes = at + tileBytes, palette_count = 16,
      metatiles = at + tileBytes + 512, metatile_bytes = metatileBytes,
      attributes = at + tileBytes + 512 + metatileBytes, attr_bytes = attrBytes,
      secondary = role == "secondary" }
    data = data .. bytes
  end
  local rom = {}
  function rom:u16(at) local a, b = data:byte(at + 1, at + 2); return a + b * 256 end
  function rom:get(at) return data:byte(at + 1) end
  function rom:readString(at, n) return data:sub(at + 1, at + n) end
  return rom, tilesets
end

local function register(pair, entry)
  Interaction.behaviors[pair] = entry.behaviors
  assert(Encounters._encounterTypes, "the engine has no encounter-type table")[pair] = entry.encounterTypes
end

local function build(pair, spec, dir)
  assert(not pair:find("__", 1, true), pair .. ': "__" in a pair name means something to the engine')
  assert(not Versions.TILESET_PAIRS[pair], pair .. " is one of the engine's own pairs")
  local started = love.timer.getTime()
  local rom, tilesets = standIn(dir, spec.primary, spec.secondary)
  local bundle = assert(Tileset.loadPair(rom, {
    tileset_pairs = { [pair] = { primary = "primary", secondary = "secondary" } }, tilesets = tilesets,
  }, pair))

  -- The pictures: every metatile's lower layers, its layer over people, and its middle layer.
  local mids = NativePack.fullMidsForPair(bundle)
  local under, over, middle = NativePack.buildLayeredIdx(bundle, mids)
  local path = nativeRoot() .. "/" .. pair .. "/"
  Tilesets.files[path .. "mids.idx"] = NativePack.encodeIdx(under)
  Tilesets.files[path .. "mids_over.idx"] = NativePack.encodeIdx(over)
  Tilesets.files[path .. "mids_mid.idx"] = NativePack.encodeIdx(middle)
  Tilesets.files[path .. "palettes.bin"] = NativePack.encodePalettes(bundle.mapPals)

  -- What each metatile does and whether wild Pokemon live on it, from its attributes
  -- (pokefirered fieldmap.c: behaviour in the low 9 bits, encounter type in bits 24 to 26),
  -- as src/import/gba/object_interactions_extract.lua fills them for the ROM's pairs.
  local behaviors, encounterTypes = {}, {}
  for _, mid in ipairs(mids) do
    local _, word = Tileset.behaviorOf(bundle, mid)
    behaviors[mid] = word % 512
    local encounter = math.floor(word / 0x1000000) % 8
    if encounter ~= 0 then encounterTypes[mid] = encounter end
  end

  local entry = { behaviors = behaviors, encounterTypes = encounterTypes, bundle = bundle, mids = mids,
    animFrom = spec.animFrom }
  Tilesets.pairs[pair] = entry
  register(pair, entry)
  -- The engine's tables of pairs: which tilesets a pair is made of (the fill outside a map's
  -- edge and the metatiles scripts swap in are looked up by the primary's name) and its tileset id.
  Versions.TILESET_PAIRS[pair] = { primary = spec.primary, secondary = spec.secondary }
  Versions.PAIR_TILESET[pair] = "FR_" .. pair:upper()
  entry.seconds = love.timer.getTime() - started
  print(("[pokemontbd] tileset pair %s: %d metatiles built in %.0f ms"):format(pair, #mids, entry.seconds * 1000))
end

function Tilesets.install(_, pairSpecs, dir)
  for pair, spec in pairs(pairSpecs) do
    if not Tilesets.pairs[pair] then build(pair, spec, dir or "mods/pokemontbd/tilesets") end
  end
  if Tilesets.installed then return end
  Tilesets.installed = true
  serve(require("src.core.game3.dataset").cache())
  serve(NativeTileset._cache)
  serve(TilesetAnim._cache)
  -- The engine replaces these tables and cache objects when it reloads its data: join them again.
  local installTileset, installAnim = NativeTileset.install, TilesetAnim.install
  function NativeTileset.install(cache, ...) serve(cache); return installTileset(cache, ...) end
  function TilesetAnim.install(cache, ...) serve(cache); return installAnim(cache, ...) end
  local installInteraction, installEncounters = Interaction.install, Encounters.installEncounterTypes
  function Interaction.install(...)
    installInteraction(...)
    for pair, entry in pairs(Tilesets.pairs) do Interaction.behaviors[pair] = entry.behaviors end
  end
  function Encounters.installEncounterTypes(...)
    installEncounters(...)
    for pair, entry in pairs(Tilesets.pairs) do register(pair, entry) end
  end
end

return Tilesets
