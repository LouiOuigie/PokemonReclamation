return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "zzexp")
  if not L.boot("new") then return L.finish() end
  local U = require("tests.drivers.util")
  local dir = os.getenv("POKEPORT_SHOT_DIR")
  local function measure(label, n, each)
    local t0 = love.timer.getTime()
    local worst = 0
    local last = t0
    for i = 1, n do
      if each then each(i) end
      U.wait(1)
      local now = love.timer.getTime()
      worst = math.max(worst, now - last)
      last = now
    end
    L.note(("%s: %.2f ms a frame, worst %.1f ms"):format(label, (love.timer.getTime() - t0) / n * 1000, worst * 1000))
  end
  game.driverSpeed = 1
  measure("no capture", 300)
  os.execute('mkdir -p "' .. dir .. '/x"')
  measure("engine capture every 2nd", 300, function(i) if i % 2 == 0 then game.capturePath = dir .. "/x/a" .. i .. ".png" end end)
  -- encode on a thread
  local thread = love.thread.newThread([[
    require("love.image")
    local ch = love.thread.getChannel("zz")
    while true do
      local job = ch:demand()
      if job == "quit" then break end
      local f = io.open(job[2], "wb")
      f:write(job[1]:encode("png"):getString())
      f:close()
    end
  ]])
  thread:start()
  local ch = love.thread.getChannel("zz")
  local shot = love.graphics.captureScreenshot
  local path
  love.graphics.captureScreenshot = function(cb)
    local p = path
    shot(function(data) ch:push({ data, p }) end)
  end
  measure("thread capture every 2nd", 300, function(i) if i % 2 == 0 then path = dir .. "/x/b" .. i .. ".png"; game.capturePath = path end end)
  measure("thread capture every frame", 300, function(i) path = dir .. "/x/c" .. i .. ".png"; game.capturePath = path end)
  L.note("left in channel " .. ch:getCount())
  ch:push("quit")
  thread:wait()
  L.finish()
end
