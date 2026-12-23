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

  -- A crash ends the run: LOVE's own handler shows the error and waits for a key,
  -- which nobody presses off-screen.
  love.errorhandler = function(message)
    print("LUA ERROR " .. debug.traceback(tostring(message), 2))
    return function() return 1 end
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

  -- A new game as a player starts it: the title screen, NEW GAME, the controls
  -- pages, Oak's speech (BOY or GIRL, the name typed on the naming screen, the
  -- rival's name taken from Oak's list), to the player's room.
  -- opts.name (capital letters), opts.girl, opts.rival (row in the list, 1 to 4),
  -- opts.at(stage) is called at each stage, for screenshots.
  -- The title screen as a player passes it: START over the intro film, A on the
  -- title, to the main menu. at(stage) is called at "title" and "menu".
  local function toMainMenu(at)
    local told = {}
    local function boot() return game.phase == "boot" and game.boot end
    for _ = 1, 900 do if boot() then break end L.wait(1) end
    for _ = 1, 3000 do -- the intro film, then the title
      if not boot() or game.boot.phase == "menu" then break end
      if game.boot.phase == "title" and not told.title then told.title = true; L.wait(240) at("title") end
      L.tap(game.boot.phase == "intro" and "start" or "a")
      L.wait(8)
    end
    for _ = 1, 600 do if boot() and (game.boot.fadeT or 0) == 0 then break end L.wait(1) end
    L.wait(10)
    at("menu")
    return L.check(boot() and game.boot.phase == "menu", "the title screen leads to the main menu")
  end
  -- CONTINUE on the main menu (its first row when there is a save).
  function L.continueThroughTitle(at)
    if not toMainMenu(at or function() end) then return false end
    L.check(game.boot.hasContinue == true and game.boot.menuIndex == 1, "the main menu offers CONTINUE first")
    L.tap("a")
    for _ = 1, 4000 do if game.phase == "field" and not Fade.isActive() then break end L.wait(1) end
    L.wait(60)
    return L.check(game.phase == "field" and game.session ~= nil, "CONTINUE on the title screen reached the field")
  end
  function L.newGameThroughTitle(opts)
    opts = opts or {}
    local Naming = require("src.ui.game3.naming")
    local at = opts.at or function() end
    local told = {}
    local function stage(s) if not told[s] then told[s] = true; at(s) end end
    local function boot() return game.phase == "boot" and game.boot end
    if not toMainMenu(at) then return false end
    L.check(not game.boot.hasContinue, "no save yet: NEW GAME is the first row")
    L.tap("a") -- NEW GAME is the first row without a save
    local letters = { A = { 1, 1 }, B = { 1, 2 }, C = { 1, 3 }, D = { 1, 4 }, E = { 1, 5 }, F = { 1, 6 },
      G = { 2, 1 }, H = { 2, 2 }, I = { 2, 3 }, J = { 2, 4 }, K = { 2, 5 }, L = { 2, 6 },
      M = { 3, 1 }, N = { 3, 2 }, O = { 3, 3 }, P = { 3, 4 }, Q = { 3, 5 }, R = { 3, 6 }, S = { 3, 7 },
      T = { 4, 1 }, U = { 4, 2 }, V = { 4, 3 }, W = { 4, 4 }, X = { 4, 5 }, Y = { 4, 6 }, Z = { 4, 7 } }
    local function typeName(name)
      local st = Naming._state
      for _ = 1, 12 do if st.name == "" then break end L.tap("b") L.wait(3) end
      for ch in name:gmatch(".") do
        local row, col = letters[ch][1], letters[ch][2]
        for _ = 1, 8 do if st.row == row then break end L.tap("down") L.wait(2) end
        for _ = 1, 12 do if st.col == col then break end L.tap(st.col < col and "right" or "left") L.wait(2) end
        L.tap("a")
        L.wait(3)
      end
      stage("naming")
      L.tap("start") -- the cursor goes to OK
      L.wait(3)
      L.tap("a")
    end
    local named = false
    for f = 1, 12000 do
      if game.phase == "field" then break end
      local scene = boot() and game.boot.newGame
      local menu = scene and scene.win and scene.win.menu
      if scene and scene.naming then
        if scene.naming.stage == "input" and not named then named = true; typeName(opts.name or "LOUIE") end
        L.wait(1)
      elseif menu and menu.kind == "gender" then
        L.wait(20)
        stage("gender")
        if opts.girl then L.tap("down") L.wait(4) end
        L.tap("a")
        L.wait(10)
      elseif menu and menu.kind == "names" then
        L.wait(20)
        for _ = 1, opts.rival or 1 do L.tap("down") L.wait(4) end
        stage("rival")
        L.tap("a")
        L.wait(10)
      elseif menu and menu.kind == "yesno" then
        L.wait(20)
        stage(scene.hasPlayerBeenNamed and "confirm-rival" or "confirm-name")
        L.tap("a")
        L.wait(10)
      elseif scene and f % 12 == 0 and not scene:fadeActive() then
        if scene.section and not told[scene.section] then L.wait(40) stage(scene.section) end
        L.tap("a")
      else
        L.wait(1)
      end
    end
    for _ = 1, 600 do if game.phase == "field" and not Fade.isActive() then break end L.wait(1) end
    L.wait(60)
    return L.check(game.phase == "field" and game.session ~= nil, "a new game through the title screen and Oak's speech")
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

  -- Press A through text and YES/NO boxes (answer: "a" for YES, "b" for NO, or a
  -- function of the text on screen that returns one of them)
  -- until stop() is true and nothing is going on.
  -- `midway` = true returns as soon as stop() is true, whatever else is going on.
  function L.through(stop, answer, limit, midway)
    local lastTap = 0
    for f = 1, limit or 6000 do
      collect()
      if stop() and (midway or not busy()) then return true end
      if f - lastTap >= 12 and Choice.isOpen() then
        lastTap = f
        L.tap(type(answer) == "function" and answer(lastPage or "") or answer or "a")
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


  -- L.through, with onPage(text) called once for every page of field text when it
  -- has been typed out and before A is pressed: the moment for a screenshot.
  function L.throughPages(stop, answer, onPage, limit, midway)
    local lastTap, told = 0, nil
    for f = 1, limit or 6000 do
      collect()
      if stop() and (midway or not busy()) then return true end
      if Message.isOpen() and not Message.isTyping() then
        local page = tostring(Message.currentPage() or "")
        if page ~= told then told = page; L.wait(2); onPage(page) end
      elseif not Message.isOpen() then
        told = nil
      end
      if f - lastTap >= 12 and Choice.isOpen() then
        lastTap = f
        L.tap(type(answer) == "function" and answer(lastPage or "") or answer or "a")
      elseif f - lastTap >= 12 and Message.isOpen() and not Message.isTyping() then
        lastTap = f
        L.tap("a")
      else
        L.wait(1)
      end
    end
    L.shot("stuck.png")
    for _, line in ipairs(seen) do L.note("said: " .. line:gsub("\n", " / ")) end
    return L.check(false, "text ran to its end")
  end

  ---------------------------------------------------------------- scene helpers (League and Kanto scenes)

  -- A new game put into a scenario start (native/mod/parts/scenarios.lua).
  function L.startScenario(scenario)
    if not L.boot("new") then return false end
    local missing = L.tbd().scenario(scenario)
    for _, what in ipairs(missing) do L.note("scenario " .. scenario .. ": not ported: " .. what) end
    L.tbd().DayNight.override = 12 -- daylight, whenever the driver runs
    L.repel()
    L.wait(40)
    return true
  end
  -- Another new game in the same process, put into a scenario start.
  function L.restartScenario(scenario)
    L.tbd().freshGame()
    for _ = 1, 4000 do if game.phase == "field" and #game.session.party == 0 then break end L.wait(1) end
    L.wait(30)
    L.tbd().scenario(scenario)
    L.repel()
    L.wait(40)
  end
  -- No wild Pokemon on the way (a REPEL's steps; the scenario teams outlevel the routes).
  function L.repel()
    require("src.core.game3.field_semantics").setVar(game.session, "repelSteps", 250)
  end
  local SceneCollision = require("src.core.game3.collision")
  local SceneTransition = require("src.core.game3.battle_transition")
  function L.where() return ("%s %d,%d"):format(tostring(game.session.map), Player.cellX, Player.cellY) end
  -- Text, a question, a script or a battle is going on (walking is not).
  function L.event()
    return Message.isOpen() or Choice.isOpen() or (Space.vm and Space.vm:isRunning()) or Battle.isActive()
      or SceneTransition.isActive()
  end
  -- Wait until the game has been waiting for the player for a few frames.
  function L.settle(limit)
    local calm = 0
    for _ = 1, limit or 900 do
      calm = (not busy() and not SceneTransition.isActive()) and calm + 1 or 0
      if calm >= 12 then return true end
      L.wait(1)
    end
    return false
  end
  -- A through text until `needle` is on screen and typed out: the moment for a picture.
  function L.untilText(needle, answer, limit)
    return L.through(function()
      return Message.isOpen() and not Message.isTyping() and tostring(Message.currentPage() or ""):gsub("\n", " "):find(needle, 1, true) ~= nil
    end, answer, limit or 3000, true)
  end
  -- One press of a direction: true when the player moved or the map changed.
  function L.step(direction)
    local map, x, y = game.session.map, Player.cellX, Player.cellY
    local function moved() return game.session.map ~= map or Player.cellX ~= x or Player.cellY ~= y end
    for _ = 1, 40 do
      if Player.moving or moved() or L.event() then break end
      game.input.state[direction] = true
      L.wait(1)
    end
    game.input.state[direction] = false
    for _ = 1, 80 do if not Player.moving then break end L.wait(1) end
    L.wait(3)
    for _ = 1, 900 do if not (Warp.isBusy() or Fade.isActive()) then break end L.wait(1) end
    return moved()
  end
  -- Walk to x,y on this map by the engine's own collision (doors on the way are
  -- walked around). Returns "there", "map" (the map changed), "event" (a script
  -- or text began) or nil (no way: a FAIL line and stuck-walk.png).
  function L.goTo(tx, ty, quietly)
    local DIRS = { { "up", 0, -1 }, { "down", 0, 1 }, { "left", -1, 0 }, { "right", 1, 0 } }
    local function key(x, y) return y * 1024 + x end
    local function firstStep()
      local sx, sy = Player.cellX, Player.cellY
      local from, queue, head = { [key(sx, sy)] = false }, { { sx, sy } }, 1
      while queue[head] do
        local x, y = queue[head][1], queue[head][2]
        head = head + 1
        if x == tx and y == ty then
          local k, first = key(x, y), nil
          while from[k] do first = from[k][1]; k = from[k][2] end
          return first
        end
        for _, d in ipairs(DIRS) do
          local nx, ny = x + d[2], y + d[3]
          local lx, ly = SceneCollision.ledgeLanding(game, x, y, d[1])
          local ok
          if lx then
            nx, ny, ok = lx, ly, true
          else
            ok = SceneCollision.canEnter(game, nx, ny, { fromX = x, fromY = y, dir = d[1], elevation = Player.currentElevation })
          end
          -- Not through a door, off the map, or (while surfing) over land: landing ends the SURF.
          if ok and not (nx == tx and ny == ty) and (SceneCollision._warps[key(nx, ny)] or not SceneCollision.inBounds(nx, ny)
            or (Player.surfing and not SceneCollision.isSurfable(SceneCollision.behavior(nx, ny) or 0))) then ok = false end
          if ok and from[key(nx, ny)] == nil and #queue < 20000 then
            from[key(nx, ny)] = { d[1], key(x, y) }
            queue[#queue + 1] = { nx, ny }
          end
        end
      end
    end
    local map, refused = game.session.map, 0
    for _ = 1, 600 do
      if L.event() then return "event" end
      if game.session.map ~= map then return "map" end
      if Player.cellX == tx and Player.cellY == ty then return "there" end
      local direction = firstStep()
      if not direction or (not L.step(direction) and not L.event()) then
        refused = refused + 1 -- somebody may be walking through
        if refused > 20 then break end
        L.wait(16)
      end
    end
    if not quietly then
      L.shot("stuck-walk.png")
      L.check(false, ("walked to %d,%d (at %s)"):format(tx, ty, L.where()))
    end
  end

  ---------------------------------------------------------------- scene helpers (rival and Slowpoke Well scenes)

  -- The opening of a trainer battle, when the trainer stands still and the line
  -- "... would like to battle!" is typed: returns the battle and the trainer's
  -- picture number (nil when the battle never opened). The moment for a picture.
  function L.trainerOpening(limit)
    for _ = 1, limit or 1500 do
      collect()
      local stage = Anim.stage and Anim.stage()
      local trainer = stage and stage.trainer and stage.trainer.enemy
      if Battle.isActive() and trainer and trainer.visible and (trainer.ox or 0) == 0 then
        local log = Ui.log()
        if #log > 0 and tostring(log[#log]):find("would like to battle", 1, true) then
          L.wait(150)
          return Battle.getState(), tonumber(trainer.picId)
        end
      end
      L.wait(1)
    end
  end
  -- Win the battle that is on: every foe at its last point, move 1 until it ends.
  -- atFirstCommand() is called once, at the first command menu (a picture).
  function L.winBattle(atFirstCommand)
    for turn = 1, 80 do
      if not L.toCommand() then return true end
      if turn == 1 and atFirstCommand then atFirstCommand() end
      L.foeToOneHp()
      L.healPlayer()
      L.useMove(1)
    end
    return L.check(false, "the battle was won within 80 turns")
  end
  -- Lose it: the player's Pokemon in front at its last point and the others fainted, the foe healed every turn.
  function L.loseBattle(atFirstCommand)
    for turn = 1, 120 do
      if not L.toCommand() then return true end
      if turn == 1 and atFirstCommand then atFirstCommand() end
      local st = Battle.getState()
      -- the others cannot come in: the battle ends when the one in front faints
      for _, mon in ipairs(st.playerParty or game.session.party) do mon.hp = 0 end -- the battle's own party
      st.player.mon.hp = 1
      local mine = Anim.present("player")
      if mine then mine.displayHp = 1 end
      st.enemy.mon.hp = st.enemy.mon.maxHp
      local theirs = Anim.present("enemy")
      if theirs then theirs.displayHp = st.enemy.mon.hp end
      L.useMove(1)
    end
    return L.check(false, "the battle was lost within 120 turns")
  end
  -- START > SAVE by button presses, YES to every question. True when the game was saved.
  function L.saveGame()
    local StartMenu = require("src.ui.game3.start_menu")
    local SaveMenu = require("src.ui.game3.save_menu")
    L.tap("start")
    for _ = 1, 60 do if StartMenu.isOpen() then break end L.wait(1) end
    local row
    for i, entry in ipairs(StartMenu.ENTRIES or {}) do if entry.id == "save" then row = i end end
    if not (StartMenu.isOpen() and row) then return L.check(false, "START has SAVE") end
    for _ = 1, 12 do
      if StartMenu.cursor == row then break end
      L.tap(StartMenu.cursor < row and "down" or "up")
      L.wait(4)
    end
    L.wait(10)
    L.tap("a")
    for _ = 1, 120 do if SaveMenu.isOpen() then break end L.wait(1) end
    L.wait(20)
    for _ = 1, 6 do
      if SaveMenu._phase == "saved" or not SaveMenu.isOpen() then break end
      L.tap("a")
      L.wait(30)
    end
    local saved = SaveMenu._phase == "saved"
    for _ = 1, 10 do
      if not busy() and not SaveMenu.isOpen() and not StartMenu.isOpen() then break end
      L.tap("a")
      L.wait(30)
    end
    return L.check(saved, "the game was saved")
  end


  -- The source text's pages (one needle per page, line breaks as spaces), in
  -- order, among `lines`.
  function L.saidInOrder(lines, needles, label)
    local from = 1
    for _, needle in ipairs(needles) do
      local found
      for i = from, #lines do
        if lines[i]:gsub("\n", " "):find(needle, 1, true) then found = i break end
      end
      if not found then
        L.check(false, label .. ": missing or out of order: " .. needle)
        for _, line in ipairs(lines) do L.note("said: " .. line:gsub("\n", " / ")) end
        return false
      end
      from = found + 1
    end
    return L.check(true, label .. " (" .. #needles .. " pages in order)")
  end

  -- A through a scene that is about to start or has started, until stop():
  -- shot(name) is called at every page of field text and at each beat
  -- ({ name, condition }: the first frame the condition holds). Returns what was
  -- said and { text, song } for each page.
  function L.playScene(shot, tag, stop, beats, midway, answer)
    local Audio = require("src.core.game3.audio")
    local page, pages, began, pending = 0, {}, false, {}
    for i, beat in ipairs(beats or {}) do pending[i] = beat end
    L.throughPages(function()
      began = began or busy()
      for i, beat in ipairs(pending) do
        if beat[2]() then
          table.remove(pending, i)
          shot(tag .. "-" .. beat[1])
          break
        end
      end
      return began and stop()
    end, answer or "a", function(text)
      page = page + 1
      local current = Audio.currentSong()
      pages[#pages + 1] = { text:gsub("\n", " "), tonumber(type(current) == "table" and current.id or current) or 0 }
      shot(("%s-page%d"):format(tag, page))
    end, 9000, midway)
    for _, beat in ipairs(pending) do L.check(false, tag .. ": the moment '" .. beat[1] .. "' never came") end
    return L.lines(), pages
  end

  ---------------------------------------------------------------- against the ROM hack's source
  local function sourceFile(path)
    local f = assert(io.open(os.getenv("TBD_ROOT") .. "/game/" .. path), path)
    local s = f:read("*a")
    f:close()
    return s
  end
  -- A trainer as game/src/data has them: party, their class's money value, a double battle or not.
  function L.sourceTeam(name)
    local C = L.tbd().ctx.C
    local trainersH, partiesH = sourceFile("src/data/trainers.h"), sourceFile("src/data/trainer_parties.h")
    local from = assert(trainersH:find("[" .. name .. "] =", 1, true), name)
    local block = trainersH:sub(from, assert(trainersH:find("\n    },", from)))
    local partyName = assert(block:match("%.party = [%u_]+%((sParty_%w+)%)"), name .. " party")
    local start = assert(partiesH:find(partyName .. "[] =", 1, true), partyName)
    local party = partiesH:sub(start, assert(partiesH:find("\n};", start)))
    local mons = {}
    for body in party:gmatch("\n    (%b{})") do
      local mon = { iv = tonumber(body:match("%.iv = (%d+)")), level = tonumber(body:match("%.lvl = (%d+)")),
        species = body:match("%.species = (SPECIES_[%w_]+)"), item = body:match("%.heldItem = (ITEM_[%w_]+)") }
      local moves = body:match("%.moves = (%b{})")
      if moves then
        mon.moves = {}
        for m in moves:gmatch("MOVE_[%w_]+") do mon.moves[#mon.moves + 1] = C.moves[m] end
      end
      mons[#mons + 1] = mon
    end
    local class = assert(block:match("%.trainerClass = (TRAINER_CLASS_[%w_]+)"))
    local value = tonumber(sourceFile("src/battle_main.c"):match("{" .. class .. ",%s*(%d+)}")) or 5
    return mons, value, block:find(".doubleBattle = TRUE", 1, true) ~= nil
  end

  -- The team in the battle against what the source says it should be (IVs, the Masters
  -- League's EVs, moves, held item, level, and the HP that follows). `powered`: the grown-up
  -- species of an ordinary Kanto trainer. Returns the prize the ROM hack pays.
  function L.checkTeam(name, powered, tag)
    local C = L.tbd().ctx.C
    local Pokemon = require("src.core.game3.pokemon")
    local mons, value, double = L.sourceTeam(name)
    local fullEv = assert(sourceFile("src/masters_league.c"):match("sFullEvTrainers%[%] = (%b{})"), "sFullEvTrainers")
    local foes = require("src.core.game3.battle").getState().foeParty
    local wrong = {}
    local function fact(ok, what) if not ok then wrong[#wrong + 1] = what end end
    fact(#foes == #mons, ("%d Pokemon, not %d"):format(#foes, #mons))
    local top, level = 0, tonumber(sourceFile("src/data/masters_league_levels.h"):match("%[" .. name .. "%] = (%d+)"))
    for _, m in ipairs(mons) do top = math.max(top, m.level) end
    local last
    for i, m in ipairs(mons) do
      local foe = foes[i]
      if not foe then break end
      local species = C.species[powered and powered[i] or m.species]
      local lvl = powered and (level - math.min(top - m.level, 3)) or m.level
      local iv = powered and 10 or math.floor(m.iv * 31 / 255)
      local ev = fullEv:find(name .. ",", 1, true) and 85 or 0
      local at = "#" .. i .. " " .. tostring(Pokemon.name(foe.species))
      last = lvl
      fact(foe.species == species, at .. " is not species " .. tostring(powered and powered[i] or m.species))
      fact(foe.level == lvl, at .. " level " .. tostring(foe.level) .. " not " .. lvl)
      for _, k in ipairs({ "hp", "atk", "def", "spe", "spa", "spd" }) do
        fact(foe.ivs[k] == iv, at .. " IV " .. k .. " " .. tostring(foe.ivs[k]) .. " not " .. iv)
        fact((foe.evs and foe.evs[k] or 0) == ev, at .. " EV " .. k .. " " .. tostring(foe.evs and foe.evs[k]) .. " not " .. ev)
      end
      local function ids(list)
        local out = {}
        for _, mv in ipairs(list) do
          local id = tonumber(type(mv) == "table" and mv.id or mv) or 0
          if id ~= 0 then out[#out + 1] = id end
        end
        return table.concat(out, ",")
      end
      local moves = (not powered) and m.moves or (Pokemon.movesAtLevel(species, lvl))
      fact(ids(foe.moves) == ids(moves), at .. " moves " .. ids(foe.moves) .. " not " .. ids(moves))
      local item = tonumber(foe.item or foe.heldItem) or 0
      local wantItem = (not powered) and m.item and C.items[m.item] or 0
      if item ~= wantItem then L.note(("%s item=%s heldItem=%s"):format(at, tostring(foe.item), tostring(foe.heldItem))) end
      fact(item == wantItem, at .. " holds " .. item .. " not " .. wantItem)
      local base = Pokemon.stats(foe.species)
      local hp = math.floor((2 * base.hp + iv + math.floor(ev / 4)) * lvl / 100) + lvl + 10
      fact(foe.maxHp == hp, at .. " max HP " .. tostring(foe.maxHp) .. " not " .. hp)
    end
    L.check(#wrong == 0, tag .. ": " .. name .. "'s team as in game/src/data" .. (#wrong > 0 and ": " .. table.concat(wrong, "; ") or ""))
    return 4 * (last or 0) * value * (double and 2 or 1)
  end

  -- The first line of each page of a text in the ROM hack's source (pages with another
  -- placeholder than {PLAYER} are left out).
  function L.sourcePages(file, label)
    local s = sourceFile(file)
    local from = assert(s:find("\n" .. label .. "::", 1, true), label)
    local text = ""
    for line in s:sub(from + 1):gmatch("[^\n]*") do
      local part = line:match('^%s*%.string%s+"(.*)"%s*$')
      if part then text = text .. part; if part:sub(-1) == "$" then break end end
    end
    local out = {}
    text = text:gsub("%$$", ""):gsub("\\p", "\1")
    for page in text:gmatch("[^\1]+") do
      local first = page:match("^(.-)\\[nl]") or page
      first = first:gsub("{PLAYER}", L.session().name)
      if not first:find("{", 1, true) then out[#out + 1] = first end
    end
    return out
  end

  return L
end
