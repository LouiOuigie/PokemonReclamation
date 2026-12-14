-- Helpers for the drivers in this folder: booting, pressing buttons, getting
-- through text and battles, checks, screenshots and clip frames.
-- Load with:  local L = dofile(os.getenv("TBD_ROOT") .. "/native/drivers/lib.lua")(game, "name")
local U = require("tests.drivers.util")

return function(game, name)
  local L = { failures = 0 }
  local dir = os.getenv("POKEPORT_SHOT_DIR")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local Battle = require("src.core.game3.battle")
  local Ui = require("src.core.game3.battle.ui")
  local Anim = require("src.core.game3.battle.anim")
  local State = require("src.core.game3.battle.state")
  local Player = require("src.core.game3.player")
  local Warp = require("src.core.game3.warp")
  local Fade = require("src.ui.game3.fade")
  local Space = require("src.core.game3.scripting.space")

  -- Under a driver the engine steps the game directly (main.lua, `if driverCo`)
  -- and skips the "core.update" hook that an ordinary run goes through. Mod
  -- scripts (world:queueScript) advance on that hook, so route the step through it.
  local ModRuntime = require("src.mods.Runtime")
  local step = game.update
  game.update = function(self, dt)
    return ModRuntime.call("core.update", function(g, d) return step(g, d) end, self, dt)
  end

  function L.check(ok, label)
    if not ok then L.failures = L.failures + 1 end
    print((ok and "PASS " or "FAIL ") .. label)
    return ok
  end
  function L.note(text) print("NOTE " .. text) end
  function L.finish()
    L.clipEnd()
    print(("%s %s failures=%d"):format(L.failures == 0 and "PASS" or "FAIL", name, L.failures))
    love.event.quit(L.failures == 0 and 0 or 1)
  end

  -- Clip frames: every second frame while a clip is open (run at --speed 1).
  local clip, clipFrame, tick, recording = nil, 0, 0, false
  local fast = game.driverSpeed
  -- L.clip(name) starts a clip; L.clipPause() and L.clipResume() cut scenes out of
  -- it. While frames are recorded the game runs at real speed.
  -- A sound recorder (rec.lua) listens through L.onClip(event, ...):
  -- "start", folder; "frame", picture number or nil, before each recorded frame; "end".
  function L.clip(clipName)
    clip, clipFrame = dir .. "/frames-" .. clipName, 0
    os.execute('rm -rf "' .. clip .. '" && mkdir -p "' .. clip .. '"')
    if L.onClip then L.onClip("start", clip) end
    L.clipResume()
  end
  function L.clipPause()
    if recording then U.wait(3) end
    recording = false
    game.driverSpeed = fast
  end
  function L.clipResume()
    recording = clip ~= nil
    if recording then game.driverSpeed = 1 end
  end
  function L.clipEnd()
    L.clipPause()
    if clip and L.onClip then L.onClip("end") end
    clip = nil
  end
  function L.wait(n)
    for _ = 1, n or 1 do
      tick = tick + 1
      if recording then
        local picture
        if tick % 2 == 0 and not game.capturePath then
          clipFrame = clipFrame + 1
          picture = clipFrame
          game.capturePath = ("%s/%05d.png"):format(clip, clipFrame)
        end
        if L.onClip then L.onClip("frame", picture) end
      end
      U.wait(1)
    end
  end
  -- U.tap, with its frame counted (and recorded, in a clip) like any other.
  function L.tap(button)
    table.insert(game.input.pressQueue, button)
    L.wait(1)
    game.input.state[button] = false
    L.wait(1)
  end
  function L.shot(file)
    local keep = recording
    recording = false
    U.still(game, dir .. "/" .. file)
    recording = keep
  end

  function L.session() return game.session end
  function L.tbd() return game.mods.exports.pokemontbd end

  -- Boot to the field: "new" skips the title and the intro, "continue" loads the save.
  function L.boot(how)
    for _ = 1, 900 do if game.phase == "field" or (game.phase == "boot" and game.boot) then break end U.wait(1) end
    if game.phase ~= "field" then
      if how == "continue" then
        game:_handleBootAction({ action = "continue" })
      else -- "new": the title screen and the opening speech are skipped
        game:_handleBootAction({ action = "new_game", name = "LOUIE", gender = 0 })
      end
    end
    for _ = 1, 4000 do if game.phase == "field" then break end U.wait(1) end
    L.wait(60)
    return L.check(game.phase == "field" and game.session ~= nil, "reached the field (" .. how .. ")")
  end

  local function busy()
    return Warp.isBusy() or Message.isOpen() or Choice.isOpen() or Fade.isActive()
      or (Space.vm and Space.vm:isRunning()) or Battle.isActive() or Player.moving
  end
  L.busy = busy

  -- Walk tile by tile; each step is checked.
  function L.walk(direction, tiles)
    local dx = direction == "left" and -1 or direction == "right" and 1 or 0
    local dy = direction == "up" and -1 or direction == "down" and 1 or 0
    for _ = 1, tiles or 1 do
      local x, y = Player.cellX + dx, Player.cellY + dy
      local map = game.session.map
      -- Hold the direction until the step starts, then let go and let it finish.
      for _ = 1, 40 do
        if Player.moving or (Player.cellX == x and Player.cellY == y) then break end
        game.input.state[direction] = true
        L.wait(1)
      end
      game.input.state[direction] = false
      for _ = 1, 60 do
        if not Player.moving then break end
        L.wait(1)
      end
      L.wait(2)
      -- Walking off the edge onto a connected map changes the coordinates: fine.
      if game.session.map == map and not (Player.cellX == x and Player.cellY == y) then
        return L.check(false, ("walk %s reached %d,%d (at %d,%d)"):format(direction, x, y, Player.cellX, Player.cellY))
      end
    end
    return true
  end
  -- Walk until something is in the way.
  function L.walkToWall(direction)
    for _ = 1, 20 do
      local x, y = Player.cellX, Player.cellY
      for _ = 1, 20 do
        if Player.moving then break end
        game.input.state[direction] = true
        L.wait(1)
      end
      game.input.state[direction] = false
      for _ = 1, 60 do if not Player.moving then break end L.wait(1) end
      L.wait(2)
      if Player.cellX == x and Player.cellY == y then return end
    end
  end
  function L.face(direction)
    if Player.facing ~= direction then
      game.input.state[direction] = true
      L.wait(2)
      game.input.state[direction] = false
      L.wait(10)
    end
  end

  -- Every line shown since the last call, field text and battle text alike.
  local seen, lastPage, logAt = {}, nil, 0
  local function collect()
    if Message.isOpen() then
      local page = tostring(Message.currentPage() or "")
      if page ~= "" and page ~= lastPage then
        lastPage = page
        seen[#seen + 1] = page
      end
    end
    if Battle.isActive() then
      local log = Ui.log()
      if #log < logAt then logAt = 0 end
      for i = logAt + 1, #log do seen[#seen + 1] = tostring(log[i]) end
      logAt = #log
    else
      logAt = 0
    end
  end
  function L.lines()
    collect()
    local out = seen
    seen = {}
    return out
  end
  function L.said(lines, needle)
    for _, line in ipairs(lines) do
      if line:gsub("\n", " "):find(needle, 1, true) then return true end
    end
    return false
  end

  -- Press A through text and YES/NO boxes (answer: "a" for YES, "b" for NO)
  -- until stop() is true and nothing is going on.
  -- `midway` = true returns as soon as stop() is true, whatever else is going on.
  function L.through(stop, answer, limit, midway)
    local lastTap = 0
    for f = 1, limit or 6000 do
      collect()
      if stop() and (midway or not busy()) then return true end
      if f - lastTap >= 12 and Choice.isOpen() then
        lastTap = f
        L.tap(answer or "a")
      elseif f - lastTap >= 12 and Message.isOpen() and not Message.isTyping() then
        lastTap = f
        L.tap("a")
      else
        L.wait(1)
      end
    end
    -- Stuck: leave what was on screen and what was said for whoever reads the log.
    L.shot("stuck.png")
    for _, line in ipairs(seen) do L.note("said: " .. line:gsub("\n", " / ")) end
    L.note(("stuck with message=%s choice=%s fade=%s script=%s battle=%s"):format(tostring(Message.isOpen()),
      tostring(Choice.isOpen()), tostring(Fade.isActive()), tostring(Space.vm and Space.vm:isRunning()), tostring(Battle.isActive())))
    return L.check(false, "text ran to its end")
  end

  -- Walk up to Max from the start tile and talk to him.
  function L.talkToMax()
    if Player.cellY ~= 5 then L.walk("up", 6 - 5) end
    L.walk("left", Player.cellX - 5)
    L.face("left")
    L.wait(10)
    L.tap("a")
    L.wait(10)
  end

  ---------------------------------------------------------------- battle

  function L.atCommand() return Battle.isActive() and Battle._phase == "command" and Ui._mode == "menu" end
  function L.battle() return Battle.getState() end
  function L.foeName() return State.displayName(Battle.getState().enemy) end

  -- Get to the next command menu (or the end of the battle), pressing A through
  -- battle text and B at "Will you change POKeMON?".
  function L.toCommand(limit)
    local lastTap, started = 0, Battle.isActive()
    for f = 1, limit or 9000 do
      collect()
      if L.atCommand() then L.wait(10) return true end
      started = started or Battle.isActive()
      -- A battle takes a moment to begin (the transition); after that, no battle means it ended.
      if not Battle.isActive() and (started or f > 600) then return false end
      if Ui.choiceActive and Ui.choiceActive() then
        if f - lastTap >= 16 then lastTap = f; L.tap("b") end
      elseif Ui.dialogPending and Ui.dialogPending() and f - lastTap >= 14 then
        lastTap = f
        L.tap("a")
      elseif Battle.isActive() and f - lastTap >= 90 then
        -- Nothing asked for a press in a while: a window that waits for A
        -- without a text line (the level-up stats).
        lastTap = f
        L.tap("a")
      else
        L.wait(1)
      end
    end
    L.shot("stuck-battle.png")
    L.check(false, "battle reached a command menu")
    return false
  end

  -- FIGHT, then the move in `slot` (1 to 4), by button presses.
  function L.useMove(slot)
    L.tap("a") -- FIGHT
    for _ = 1, 60 do if Ui._mode ~= "menu" then break end L.wait(1) end
    L.wait(8)
    -- The cursor remembers the last move: steer it by where it is (1 2 over 3 4).
    for _ = 1, 8 do
      local at = Ui._moveIndex or 1
      if at == slot then break end
      local atColumn, column = (at - 1) % 2, (slot - 1) % 2
      if atColumn ~= column then
        L.tap(column > atColumn and "right" or "left")
      else
        L.tap(slot > at and "down" or "up")
      end
      L.wait(4)
    end
    if Ui._moveIndex ~= slot then L.check(false, "move cursor reached slot " .. slot) end
    L.tap("a")
    L.wait(10)
  end

  -- Test cheats, as the ROM scenarios use FLAG_CHEAT_ONE_HIT_KO / NO_DAMAGE.
  function L.foeToOneHp()
    local st = Battle.getState()
    st.enemy.mon.hp = 1
    local present = Anim.present("enemy")
    if present then present.displayHp = 1 end
  end
  -- More HP than any hit takes (a critical SURF knocks a healthy TYPHLOSION out in
  -- one turn, and the driver's moves belong to the Pokemon in front).
  function L.healPlayer()
    local st = Battle.getState()
    st.player.mon.hp = 999
    local present = Anim.present("player")
    if present then present.displayHp = st.player.mon.hp end
  end

  return L
end
