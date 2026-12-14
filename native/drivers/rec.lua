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
-- The log's lines:
--   source ID file PATH | data FILE RATE BITS CHANNELS | queue FILE RATE BITS CHANNELS FIRST
--          (FIRST: the place in the Source's stream of the file's first sample)
--   frame UPDATE SECONDS PICTURE MAP    one recorded game frame: the count of game
--          updates, the clock, the number of the picture taken of it or "-"
--   play ID SAMPLE VOLUME PITCH LOOPING a Source heard during that frame
--
-- The soundtrack is laid out along the real clock, so a clip must run at real
-- speed. The engine's screenshot code compresses each picture between two frames,
-- which slows the game to 40 frames a second; here that work goes to a thread.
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

local dir, log, clipNumber = nil, nil, 0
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
    -- Until a clip hears this Source keep only the buffers that are still to be played.
    if not (log and q.clip == clipNumber) then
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
      local first = what.starts[#what.starts - #what.chunks + 1] or what.queued
      log:write(("source %d queue audio-queue-%d.raw %d %d %d %d\n"):format(what.id, what.id,
        what.rate, what.bits, what.channels, first))
    else
      unknown = true
    end
    what.clip = clipNumber
  end

  local updates, picture, wanted = 0, nil, false
  local first, last, frames -- the clock at the clip's first and latest frame
  local function record()
    local now, session = love.timer.getTime(), game.session
    first, last, frames = first or now, now, frames + 1
    log:write(("frame %d %.6f %s %s\n"):format(updates, now, picture or "-", tostring(session and session.map)))
    for source, what in pairs(sources) do
      local alive, playing = pcall(source.isPlaying, source)
      if not alive then
        sources[source] = nil -- the engine released it
      elseif playing then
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

  -- A clip's pictures are taken here instead of by the engine, and compressed
  -- and written by a thread.
  local jobs = love.thread.getChannel("tbd-rec-pictures")
  local writer

  local step = game.update
  game.update = function(self, dt)
    local result = step(self, dt)
    updates = updates + 1
    if wanted then
      wanted = false
      record()
      if picture then
        local path = ("%s/%05d.png"):format(dir, picture)
        love.graphics.captureScreenshot(function(image) jobs:push({ image, path }) end)
      end
    end
    return result
  end

  function L.onClip(event, value)
    if event == "start" then
      dir, clipNumber, filtered, unknown = value, clipNumber + 1, false, false
      first, frames = nil, 0
      log = assert(io.open(dir .. "/audio.log", "w"))
      writer = love.thread.newThread([[
        require("love.image")
        local jobs = love.thread.getChannel("tbd-rec-pictures")
        while true do
          local job = jobs:demand()
          if job == "end" then return end
          local file = assert(io.open(job[2], "wb"))
          file:write(job[1]:encode("png"):getString())
          file:close()
        end
      ]])
      writer:start()
    elseif event == "frame" then
      wanted, picture = true, value
      if picture then game.capturePath = nil end -- lib.lua just asked the engine for it
    elseif event == "end" then
      log:close()
      log = nil
      jobs:push("end")
      writer:wait()
      assert(not writer:getError(), writer:getError())
      -- mix.py lays the sound along the clock, so the game must have kept to it.
      local each = frames > 1 and (last - first) / (frames - 1) * 1000 or 0
      L.note(("sound: %d frames recorded, %.2f ms each by the clock (60 a second is 16.67)"):format(frames, each))
      if filtered then L.note("sound: a low-pass filter was set during the clip; the soundtrack has the unfiltered sound") end
      if unknown then L.note("sound: a Source made from neither a file path nor SoundData played; it is missing from the soundtrack") end
    end
  end
end
