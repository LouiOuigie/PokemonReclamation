-- Sound for clips. Drivers run muted and this Mac has no way to record its own
-- output, so the soundtrack is rebuilt afterwards (recomp/mix.py) from what the
-- engine really played. A driver loads this file on its first line, outside its
-- function, because the Sources must be watched from before the first song starts:
--   local record = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/rec.lua")
--   return function(game)
--     local L = dofile(...lib.lua)(game, "name")
--     record(game, L)      -- from here L.clip records sound too
--
-- Every sound the engine makes leaves through one of three kinds of LOVE Source,
-- and all three are watched here, below the engine's own audio code:
--   file   love.audio.newSource(path): the mod's wav songs (src/core/Music.lua)
--   data   love.audio.newSource(SoundData): sound effects, cries, fanfares, text
--          blips, already rendered by the GBA synthesiser (src/core/game3/audio.lua)
--   queue  love.audio.newQueueableSource: native GBA music, rendered by a worker
--          thread and handed over 8192 samples at a time
-- While a clip records, each frame notes which Sources are playing, at which
-- sample, how loud and at what pitch, and the samples themselves are saved once.
-- All of it goes into the clip's folder: audio.log plus audio-*.raw.
--
-- Not captured: a Source's low-pass filter (the options menu's music filter).
local sources = setmetatable({}, { __mode = "k" }) -- Source -> what it plays
local count = 0
local function track(source, what)
  count = count + 1
  what.id = count
  sources[source] = what
  return source
end

local newSource = love.audio.newSource
love.audio.newSource = function(from, ...)
  local source = newSource(from, ...)
  if type(from) == "string" then
    return track(source, { kind = "file", path = from })
  elseif type(from) == "userdata" and from:typeOf("SoundData") then
    return track(source, { kind = "data", data = from })
  end
  return track(source, { kind = "other" }) -- a Decoder or File: nothing in this game makes one
end
local function trackQueue(source, rate, bits, channels, buffers)
  return track(source, { kind = "queue", rate = rate, bits = bits, channels = channels, buffers = buffers,
    queued = 0, chunks = {}, starts = {} })
end
local newQueue = love.audio.newQueueableSource
love.audio.newQueueableSource = function(rate, bits, channels, buffers)
  return trackQueue(newQueue(rate, bits, channels, buffers), rate, bits, channels, buffers or 8)
end
-- The engine makes its music Source while the game loads, before any driver
-- file is read. Nothing has been queued on it yet: buffers arrive from the
-- first frame on.
do
  local Audio = require("src.core.game3.audio")
  local music = Audio._bgmSource
  if music then
    local buffers = require("src.core.game3.m4a_player").BUFFER_COUNT
    assert(music:getFreeBufferCount() == buffers, "music was queued before rec.lua loaded")
    trackQueue(music, Audio._bgmRate, 16, 2, buffers)
  end
end

local dir, log, clipNumber, frame = nil, nil, 0, nil
local filtered, unknown = false, false

-- All Sources share one method table.
local methods = getmetatable(newSource(love.sound.newSoundData(16, 44100, 16, 1), "static")).__index
local clone, queue, setFilter = methods.clone, methods.queue, methods.setFilter
methods.clone = function(self)
  local copy, what = clone(self), sources[self]
  assert(what and what.kind ~= "queue", "only file and data Sources are cloned")
  return track(copy, { kind = what.kind, path = what.path, data = what.data })
end
-- A queue Source is fed a buffer at a time. Its samples are kept as one long
-- stream; `starts` is where in that stream each of the latest buffers began.
methods.queue = function(self, data, ...)
  local q = sources[self]
  assert(q and select("#", ...) == 0, "the engine queues whole SoundData objects")
  local accepted = queue(self, data)
  if accepted then
    if not log then -- outside a clip keep only the buffers that are still to be played
      while #q.chunks >= q.buffers do table.remove(q.chunks, 1) end
    end
    q.chunks[#q.chunks + 1] = data:getString()
    q.starts[#q.starts + 1] = q.queued
    if #q.starts > q.buffers then table.remove(q.starts, 1) end
    q.queued = q.queued + data:getSampleCount()
  end
  return accepted
end
-- tell() counts from the oldest buffer the Source still holds (LOVE drops the
-- played ones on its audio thread, hence the retry).
local function queuePosition(source, q)
  for _ = 1, 4 do
    local held = q.buffers - source:getFreeBufferCount()
    local at = source:tell("samples")
    if held == q.buffers - source:getFreeBufferCount() then
      return (q.starts[#q.starts - held + 1] or q.queued) + at
    end
  end
  error("the music Source's buffers kept changing")
end
methods.setFilter = function(self, settings, ...)
  if log and settings then filtered = true end
  return setFilter(self, settings, ...)
end

return function(game, L)
  local function save(name, bytes, mode)
    local file = assert(io.open(dir .. "/" .. name, mode))
    file:write(bytes)
    file:close()
  end

  -- A Source's description and samples, written the first time a clip hears it.
  local sounds = setmetatable({}, { __mode = "k" }) -- SoundData -> its file in this clip
  local function describe(what)
    if what.kind == "file" then
      log:write(("source %d file %s/%s\n"):format(what.id, love.filesystem.getRealDirectory(what.path), what.path))
    elseif what.kind == "data" then
      local data = what.data
      local known = sounds[data]
      if not (known and known.clip == clipNumber) then
        known = { clip = clipNumber, name = ("audio-sound-%d.raw"):format(what.id) }
        sounds[data] = known
        save(known.name, data:getString(), "wb")
      end
      log:write(("source %d data %s %d %d %d\n"):format(what.id, known.name,
        data:getSampleRate(), data:getBitDepth(), data:getChannelCount()))
    elseif what.kind == "queue" then
      -- The file holds the stream from the oldest sample still in memory.
      local first = what.starts[#what.starts - #what.chunks + 1] or what.queued
      log:write(("source %d queue audio-queue-%d.raw %d %d %d %d\n"):format(what.id, what.id,
        what.rate, what.bits, what.channels, first))
    else
      unknown = true
    end
    what.clip = clipNumber
  end

  local function record()
    local session = game.session
    log:write(("frame %.6f %s %s\n"):format(love.timer.getTime(), frame.picture or "-",
      tostring(session and session.map)))
    for source, what in pairs(sources) do
      if source:isPlaying() then
        if what.clip ~= clipNumber then describe(what) end
        local at = what.kind == "queue" and queuePosition(source, what) or source:tell("samples")
        log:write(("play %d %d %.4f %.4f %d\n"):format(what.id, at, source:getVolume(), source:getPitch(),
          source:isLooping() and 1 or 0))
      end
      if what.kind == "queue" and what.clip == clipNumber and #what.chunks > 0 then
        save(("audio-queue-%d.raw"):format(what.id), table.concat(what.chunks), "ab")
        what.chunks = {}
      end
    end
  end

  local step = game.update
  game.update = function(self, dt)
    local result = step(self, dt)
    if log and frame then
      record()
      frame = nil
    end
    return result
  end

  function L.onClip(event, value)
    if event == "start" then
      dir, clipNumber, filtered, unknown = value, clipNumber + 1, false, false
      log = assert(io.open(dir .. "/audio.log", "w"))
    elseif event == "frame" then
      frame = { picture = value }
    elseif event == "end" then
      log:close()
      log = nil
      if filtered then L.note("sound: a low-pass filter was set during the clip; the soundtrack has the unfiltered sound") end
      if unknown then L.note("sound: a Source made from neither a file path nor SoundData played; it is missing from the soundtrack") end
    end
  end
end
