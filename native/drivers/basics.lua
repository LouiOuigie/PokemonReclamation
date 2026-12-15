-- phases: play resume
-- The basics of the imported game, by button presses only: a new game from the
-- title screen, the first Pokemon, a wild battle, the Poke Mart, SAVE; then a
-- second launch that picks CONTINUE on the title screen.
-- Run: tools/native.py run basics       pictures: tools/native.py sheet .tbd/native/basics
local root = os.getenv("TBD_ROOT")
local phase = os.getenv("TBD_PHASE")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "basics-" .. phase)
  local Player = require("src.core.game3.player")
  local Collision = require("src.core.game3.collision")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local Battle = require("src.core.game3.battle")
  local Transition = require("src.core.game3.battle_transition")
  local Warp = require("src.core.game3.warp")
  local Fade = require("src.ui.game3.fade")
  local Space = require("src.core.game3.scripting.space")
  local Field = require("src.core.game3.field")
  local Objects = require("src.core.game3.objects")
  local Pokemon = require("src.core.game3.pokemon")
  local Bag = require("src.core.game3.bag")
  local Ui = require("src.core.game3.battle.ui")
  local ctx

  local shots = 0
  local function shot(name)
    shots = shots + 1
    L.shot(("%s%02d-%s.png"):format(phase == "play" and "1" or "2", shots, name))
  end
  local function sess() return L.session() end
  local function where() return ("%s %d,%d"):format(tostring(sess().map), Player.cellX, Player.cellY) end
  local function at(map, x, y) return sess().map == map and (not x or (Player.cellX == x and Player.cellY == y)) end

  -- Something other than walking is going on: text, a question, a script, a battle.
  local function event()
    return Message.isOpen() or Choice.isOpen() or (Space.vm and Space.vm:isRunning()) or Battle.isActive()
      or Transition.isActive() or Field.locked
  end
  local function quiet() return not event() and not L.busy() end
  -- Wait until the game has been waiting for the player for a few frames.
  local function settle(limit)
    local calm = 0
    for _ = 1, limit or 900 do
      calm = quiet() and calm + 1 or 0
      if calm >= 12 then return true end
      L.wait(1)
    end
    return false
  end
  -- A through text; `answer` as in L.through. Ends when the player can walk again.
  local function talk(answer, limit) return L.through(quiet, answer, limit) end
  -- A through text until `needle` is on screen and fully typed: the moment for a picture.
  local function untilText(needle, answer, limit)
    return L.through(function()
      return Message.isOpen() and not Message.isTyping() and tostring(Message.currentPage() or ""):find(needle, 1, true) ~= nil
    end, answer, limit or 3000, true)
  end
  local function said(lines, needle, label)
    if L.check(L.said(lines, needle), label) then return true end
    for _, line in ipairs(lines) do L.note("said: " .. line:gsub("\n", " / ")) end
  end

  ------------------------------------------------------------------ walking

  local DIRS = { { "up", 0, -1 }, { "down", 0, 1 }, { "left", -1, 0 }, { "right", 1, 0 } }
  local MB_TALL_GRASS = 0x02 -- pokefirered/include/constants/metatile_behaviors.h
  local function grass(x, y) return Collision.behavior(x, y) == MB_TALL_GRASS end

  -- The first button of a shortest way to x,y, by the engine's own collision
  -- (ledges are hopped). Doors and stairs on the way are walked around; tall
  -- grass is too when `noGrass`.
  local function firstStep(tx, ty, noGrass)
    local sx, sy = Player.cellX, Player.cellY
    local key = function(x, y) return y * 1024 + x end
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
        local lx, ly = Collision.ledgeLanding(game, x, y, d[1])
        local ok
        if lx then
          nx, ny, ok = lx, ly, true
        else
          ok = Collision.canEnter(game, nx, ny, { fromX = x, fromY = y, dir = d[1], elevation = Player.currentElevation })
        end
        local target = nx == tx and ny == ty
        if ok and not target and (Collision._warps[key(nx, ny)] or (noGrass and grass(nx, ny))) then ok = false end
        if ok and from[key(nx, ny)] == nil then
          from[key(nx, ny)] = { d[1], key(x, y) }
          queue[#queue + 1] = { nx, ny }
        end
      end
    end
  end

  -- One press of a direction: true when the player moved or the map changed.
  local function step(direction)
    local map, x, y = sess().map, Player.cellX, Player.cellY
    local function moved() return sess().map ~= map or Player.cellX ~= x or Player.cellY ~= y end
    for _ = 1, 40 do
      if Player.moving or moved() or event() then break end
      game.input.state[direction] = true
      L.wait(1)
    end
    game.input.state[direction] = false
    for _ = 1, 80 do if not Player.moving then break end L.wait(1) end
    L.wait(3)
    for _ = 1, 900 do if not (Warp.isBusy() or Fade.isActive()) then break end L.wait(1) end
    return moved()
  end

  local onBattle -- set below: what to do with a wild Pokemon met on the way

  -- Walk to x,y on this map. Returns "there", "map" (the map changed: a door, a
  -- map edge), "event" (a script or text began) or nil (no way).
  local function goTo(x, y, opts)
    opts = opts or {}
    local map, refused = sess().map, 0
    for _ = 1, 400 do
      if Battle.isActive() or Transition.isActive() then
        onBattle()
      elseif event() then
        return "event"
      elseif sess().map ~= map then
        return "map"
      elseif Player.cellX == x and Player.cellY == y then
        return "there"
      else
        local direction = firstStep(x, y, not opts.grass) or firstStep(x, y, false)
        if not direction then
          refused = refused + 1 -- somebody may be standing in the way
          if refused > 20 then break end
          L.wait(30)
        elseif not step(direction) and not event() then
          refused = refused + 1
          if refused > 20 then break end
          L.wait(10)
        end
      end
    end
    L.shot("stuck-walk.png")
    L.check(false, ("walked to %d,%d (at %s)"):format(x, y, where()))
  end
  local function walkTo(x, y, opts)
    local how = goTo(x, y, opts)
    for _ = 1, 3 do -- something started on the way (a person with something to say): hear it, go on
      if how ~= "event" then break end
      L.through(quiet)
      how = goTo(x, y, opts)
    end
    return L.check(how == "there", ("walked to %d,%d: %s, at %s"):format(x, y, tostring(how), where()))
  end
  -- Keep pressing a direction until the map changes (a door mat, a map edge).
  local function leave(direction, to)
    local map = sess().map
    for _ = 1, 30 do
      if sess().map ~= map then break end
      if Battle.isActive() or Transition.isActive() then onBattle() else step(direction) end
    end
    settle()
    return L.check(sess().map == to, ("%s from %s leads to %s: at %s"):format(direction, map, to, where()))
  end
  -- Stairs: walk onto them and keep pressing the way they lead.
  local function stairs(x, y, to)
    if goTo(x, y) == "there" then
      local direction = Collision.stairWarpDir(Collision.behavior(x, y))
      if L.check(direction ~= nil, ("%d,%d is a staircase"):format(x, y)) then step(direction) end
    end
    settle()
    return L.check(sess().map == to, ("the stairs lead to %s: at %s"):format(to, where()))
  end
  -- Stand next to the person or thing at x,y, face it and press A.
  local function interact(x, y, side)
    for _, d in ipairs(DIRS) do
      if not side or d[1] == side then
        local px, py = x - d[2], y - d[3]
        if (Player.cellX == px and Player.cellY == py) or firstStep(px, py, true) then
          if goTo(px, py) ~= "there" then return false end
          L.face(d[1])
          L.wait(6)
          L.lines()
          L.tap("a")
          L.wait(10)
          return true
        end
      end
    end
    return L.check(false, ("a free tile next to %d,%d"):format(x, y))
  end

  ------------------------------------------------------------------ battles

  local function lead() return sess().party[1] end
  -- FIGHT with the first move until the battle is over. Returns the lines shown.
  local function fight(picture)
    if not L.check(L.toCommand(3000), "the battle reached its command menu") then return {} end
    if picture then shot(picture) end
    for _ = 1, 60 do
      L.useMove(1)
      if not L.toCommand() then break end
    end
    for _ = 1, 900 do if not Battle.isActive() then break end L.tap("a") L.wait(10) end
    local lines = L.lines()
    talk()
    for _, line in ipairs(L.lines()) do lines[#lines + 1] = line end
    return lines
  end
  local function run()
    for _ = 1, 30 do -- "Can't escape!" now and then: again at the next menu
      if not L.toCommand(3000) then break end
      for _ = 1, 4 do -- RUN is the fourth command (FIGHT BAG / POKeMON RUN); the cursor is remembered
        local index = Ui._menuIndex or 1
        if index == 4 then break end
        L.tap(index <= 2 and "down" or "right")
        L.wait(6)
      end
      L.check(Ui._menuIndex == 4, "the cursor is on RUN")
      L.tap("a")
      L.wait(20)
    end
    talk()
    L.lines()
  end
  local wild = { met = 0, won = 0 }
  local firstWildBattle
  onBattle = function()
    wild.met = wild.met + 1
    if not wild.checked and sess().map == "FR_ROUTE_1" then
      firstWildBattle()
      wild.won = wild.won + 1
    else -- one fight is the check; a level 6 BULBASAUR with TACKLE does not survive many more
      wild.fled = (wild.fled or 0) + 1
      run()
    end
  end

  -- Walk off this map's north or south edge (any tile of the edge row that can be reached).
  local function offEdge(direction, to)
    local y = direction == "up" and 0 or Collision._heightCells - 1
    for x = 0, Collision._widthCells - 1 do
      if (Player.cellX == x and Player.cellY == y) or firstStep(x, y, false) then
        if not walkTo(x, y) then return false end
        return leave(direction, to)
      end
    end
    return L.check(false, "a way to the " .. direction .. " edge of " .. tostring(sess().map))
  end

  -- A wild battle looked at closely: its pictures, its text, the experience.
  firstWildBattle = function()
    if not L.check(L.toCommand(3000), "the wild battle reached its command menu") then return end
    local st, mon = L.battle(), lead()
    local foe, level, exp = L.foeName(), st.enemy.mon.level, mon.exp
    L.check(st.wild ~= false and level >= 2 and level <= 5, ("a wild %s at level %d on Route 1"):format(foe, level))
    shot("wild-battle")
    local intro = L.lines()
    said(intro, "Wild " .. foe .. " appeared!", "the wild Pokemon is announced")
    L.tap("a") -- FIGHT: the move list
    L.wait(30)
    shot("wild-moves")
    L.tap("b")
    L.wait(20)
    local expShown, attackShown, lines = false, false, {}
    local function keep() for _, line in ipairs(L.lines()) do lines[#lines + 1] = line end end
    for _ = 1, 30 do
      L.useMove(1)
      if not attackShown then
        attackShown = true
        L.wait(50)
        shot("wild-attack")
      end
      -- to the next menu or the end, stopping once at the experience line
      local last = 0
      for f = 1, 3000 do
        keep()
        if not expShown and Message.isOpen() and not Message.isTyping()
            and tostring(Message.currentPage() or ""):find("EXP. Points", 1, true) then
          expShown = true
          shot("wild-exp")
        end
        if L.atCommand() or not Battle.isActive() then break end
        if Ui.dialogPending and Ui.dialogPending() and f - last >= 14 then last = f; L.tap("a") else L.wait(1) end
      end
      keep()
      if not L.toCommand() then break end
    end
    for _ = 1, 900 do if not Battle.isActive() then break end keep() L.tap("a") L.wait(10) end
    keep()
    talk()
    L.check(lead().hp > 0, "BULBASAUR won: HP " .. lead().hp)
    said(lines, "Wild " .. foe .. " fainted!", "the wild Pokemon fainted")
    said(lines, "BULBASAUR gained", "the experience text was shown")
    L.check(expShown, "the experience line was on screen")
    L.check(mon.exp > exp, ("experience went up: %d to %d"):format(exp, mon.exp))
    L.check(at("FR_ROUTE_1") and quiet(), "back on Route 1 after the battle: " .. where())
    shot("after-wild-battle")
    wild.checked = true
  end

  -- START, then the row `id` of the menu.
  local function startMenu(id, picture)
    local StartMenu = require("src.ui.game3.start_menu")
    L.tap("start")
    for _ = 1, 60 do if StartMenu.isOpen() then break end L.wait(1) end
    if not L.check(StartMenu.isOpen(), "START opens the menu") then return false end
    local row, labels = nil, {}
    for i, entry in ipairs(StartMenu.ENTRIES) do
      labels[i] = tostring(entry.label)
      if entry.id == id then row = i end
    end
    L.note("START menu: " .. table.concat(labels, ", "))
    if not L.check(row ~= nil, "the menu has " .. id) then return false end
    for _ = 1, 12 do
      if StartMenu.cursor == row then break end
      L.tap(StartMenu.cursor < row and "down" or "up")
      L.wait(4)
    end
    L.wait(10)
    if picture then shot(picture) end
    L.tap("a")
    L.wait(10)
    return true
  end

  local stateFile = os.getenv("POKEPORT_SHOT_DIR") .. "/saved-state.txt"
  local function describe()
    local party = {}
    for i, mon in ipairs(sess().party) do
      party[i] = ("%s L%d exp %d hp %d/%d"):format(Pokemon.name(mon.species), mon.level, mon.exp, mon.hp, mon.maxHp)
    end
    return ("%s %d,%d facing %s | %s and rival %s | money %d | party: %s | POKE BALLs %d, POTIONs %d | pokedex flag %s"):format(
      tostring(sess().map), Player.cellX, Player.cellY, tostring(Player.facing), tostring(sess().name), tostring(sess().rivalName),
      sess().money, table.concat(party, "; "), Bag.get(sess().bag, ctx.item("POKE_BALL")) or 0,
      Bag.get(sess().bag, ctx.item("POTION")) or 0, tostring(ctx.flag("FLAG_SYS_POKEDEX_GET")))
  end

  ------------------------------------------------------------------ play
  if phase == "play" then
    -- 1. NEW GAME on the title screen, Oak's speech, the room.
    if not L.newGameThroughTitle({ name = "LOUIE", rival = 1, at = shot }) then return L.finish() end
    ctx = L.tbd().ctx
    if L.tbd().DayNight then L.tbd().DayNight.override = 12 end -- noon, whenever the test runs
    L.check(at("FR_PLAYERS_HOUSE_2F"), "in the player's room: " .. where())
    L.check(sess().name == "LOUIE" and sess().rivalName == "GREEN",
      ("the name typed and the rival's name chosen: %s, %s"):format(tostring(sess().name), tostring(sess().rivalName)))
    L.check(#sess().party == 0 and sess().money == 3000, ("no Pokemon, ¥3000: %d, %d"):format(#sess().party, sess().money))
    settle()
    shot("room")

    -- 2. Downstairs, outside, into the grass: Oak, his lab, a starter, the rival.
    stairs(10, 2, "FR_PLAYERS_HOUSE_1F")
    shot("downstairs")
    walkTo(4, 8)
    leave("down", "FR_PALLET_TOWN")
    shot("pallet-town")
    L.lines()
    L.check(goTo(12, 1) == "event", "walking north out of Pallet Town starts something: " .. where())
    untilText("Don't go out")
    shot("oak-stops-you")
    L.through(function() return at("FR_OAKS_LAB") and Message.isOpen() and not Message.isTyping() end, "a", 6000, true)
    shot("in-the-lab")
    talk()
    local lines = L.lines()
    said(lines, "Don't go out", "OAK calls the player back")
    said(lines, "choose", "OAK offers a POKéMON in his lab")
    L.check(at("FR_OAKS_LAB"), "in OAK's lab: " .. where())

    -- The ball on the left of the table is BULBASAUR's.
    interact(8, 4, "up")
    untilText("BULBASAUR")
    shot("bulbasaur-ball")
    L.through(function() return #sess().party == 1 and Message.isOpen() and not Message.isTyping() end,
      function(text) return text:find("nickname", 1, true) and "b" or "a" end, 3000, true)
    shot("received-bulbasaur")
    talk(function(text) return text:find("nickname", 1, true) and "b" or "a" end)
    lines = L.lines()
    said(lines, "received the BULBASAUR", "the player received BULBASAUR")
    said(lines, "I'll take this one, then!", "the rival takes his")
    local mon = lead()
    L.check(mon and mon.species == ctx.species("BULBASAUR") and mon.level == 5 and (mon.nickname or "") == "",
      ("a BULBASAUR at level 5 with no nickname: %s level %s"):format(mon and Pokemon.name(mon.species), mon and mon.level))
    shot("after-choosing")

    -- Walking to the door: the rival's challenge.
    L.check(goTo(6, 8) == "event", "the rival stops the player on the way out: " .. where())
    L.through(function() return Battle.isActive() end, "a", 3000, true)
    local hp = lead().hp
    lines = fight("rival-battle")
    said(lines, "GREEN", "the rival is named in the battle's text")
    local won = sess().money > 3000 -- his prize money
    L.note(("the rival battle was %s: BULBASAUR's HP %d to %d, money %d, level %d"):format(won and "won" or "lost",
      hp, lead().hp, sess().money, lead().level))
    L.check(at("FR_OAKS_LAB") and quiet(), "back in the lab after the battle: " .. where())
    L.check(Objects.at(5, 4) == nil, "the rival has left the lab")
    shot("after-rival")

    -- Home first: Mom heals the party.
    walkTo(6, 12)
    leave("down", "FR_PALLET_TOWN")
    walkTo(6, 8)
    leave("up", "FR_PLAYERS_HOUSE_1F")
    interact(8, 4)
    untilText("rest")
    shot("mom")
    talk()
    L.check(lead().hp == lead().maxHp, ("Mom healed BULBASAUR: %d/%d"):format(lead().hp, lead().maxHp))
    walkTo(4, 8)
    leave("down", "FR_PALLET_TOWN")

    -- FireRed's own lesson for a player who has not pressed START yet: the woman
    -- by the way out shows her copy of the sign.
    L.lines()
    L.check(goTo(13, 1) == "event", "the woman at the way out stops the player: " .. where())
    untilText("START")
    shot("sign-lady")
    talk()
    said(L.lines(), "Press START to open the MENU!", "she shows the TRAINER TIPS sign")

    -- 3. Route 1: the tall grass, a wild Pokemon, FIGHT to the end.
    offEdge("up", "FR_ROUTE_1")
    shot("route-1")
    for _ = 1, 40 do -- up and down the first patch of grass until something appears
      if wild.checked then break end
      for y = Collision._heightCells - 1, 0, -1 do
        for x = 0, Collision._widthCells - 1 do
          if not wild.checked and grass(x, y) and not (Player.cellX == x and Player.cellY == y) and firstStep(x, y, false) then
            goTo(x, y, { grass = true })
          end
        end
        if wild.checked then break end
      end
    end
    L.check(wild.checked, "a wild Pokemon appeared in Route 1's grass")

    -- 4. Viridian City's Poke Mart: the parcel first, as in FireRed.
    offEdge("up", "FR_VIRIDIAN_CITY")
    shot("viridian-city")
    walkTo(36, 20)
    L.lines()
    step("up")
    L.through(function() return at("FR_VIRIDIAN_CITY_MART") and Message.isOpen() and not Message.isTyping() end, "a", 3000, true)
    shot("mart-parcel")
    talk()
    lines = L.lines()
    said(lines, "PALLET TOWN", "the clerk asks about PALLET TOWN")
    L.check(Bag.has(sess().bag, ctx.item("OAKS_PARCEL"), 1), "OAK'S PARCEL is in the bag")
    walkTo(4, 7)
    leave("down", "FR_VIRIDIAN_CITY")

    -- The Pokemon Center: the nurse heals over her counter.
    walkTo(26, 27)
    leave("up", "FR_VIRIDIAN_CITY_POKEMON_CENTER_1F")
    walkTo(7, 4)
    L.face("up")
    L.lines()
    L.tap("a")
    untilText("Welcome")
    shot("nurse")
    L.through(function() return lead().hp == lead().maxHp end, "a", 3000, true)
    L.wait(40)
    shot("nurse-healing")
    talk()
    lines = L.lines()
    said(lines, "We hope to see you again", "the nurse's goodbye")
    L.check(lead().hp == lead().maxHp, ("the nurse healed BULBASAUR: %d/%d"):format(lead().hp, lead().maxHp))
    walkTo(7, 8)
    leave("down", "FR_VIRIDIAN_CITY")
    offEdge("down", "FR_ROUTE_1")
    offEdge("down", "FR_PALLET_TOWN")
    interact(16, 16) -- the sign of the lab
    L.through(function() return Message.isOpen() and not Message.isTyping() end, "a", 300, true)
    shot("sign")
    talk()
    said(L.lines(), "OAK POKéMON RESEARCH LAB", "the lab's sign")
    walkTo(16, 14)
    leave("up", "FR_OAKS_LAB")
    interact(6, 3, "up")
    untilText("POKéDEX")
    shot("oak-pokedex")
    talk()
    lines = L.lines()
    said(lines, "received the POKéDEX", "the POKéDEX was given")
    L.check(ctx.flag("FLAG_SYS_POKEDEX_GET") and not Bag.has(sess().bag, ctx.item("OAKS_PARCEL"), 1),
      "the POKéDEX flag is set and the parcel is gone")
    local balls = Bag.get(sess().bag, ctx.item("POKE_BALL")) or 0
    L.check(balls == 5, "OAK's five POKé BALLS: " .. balls)
    shot("after-pokedex")

    -- Back to Viridian City to shop.
    walkTo(6, 12)
    leave("down", "FR_PALLET_TOWN")
    offEdge("up", "FR_ROUTE_1")
    offEdge("up", "FR_VIRIDIAN_CITY")
    walkTo(36, 20)
    leave("up", "FR_VIRIDIAN_CITY_MART")
    settle()
    local Shop = require("src.ui.game3.shop_menu")
    if not firstStep(3, 3, true) then walkTo(4, 3) else walkTo(3, 3) end
    L.face("left")
    L.tap("a")
    for _ = 1, 600 do
      if Shop.isOpen() then break end
      if Message.isOpen() and not Message.isTyping() then L.tap("a") end
      L.wait(6)
    end
    if L.check(Shop.isOpen() and Shop.mode == "root", "the clerk opens the mart menu") then
      L.wait(20)
      shot("mart-menu")
      local money = sess().money
      L.tap("a") -- BUY
      for _ = 1, 300 do if Shop.mode == "buy" and not Shop._fading then break end L.wait(1) end
      L.wait(20)
      local ball, row = ctx.item("POKE_BALL"), nil
      for i, id in ipairs(Shop._items) do if (type(id) == "table" and id.id or id) == ball then row = i end end
      if L.check(Shop.mode == "buy" and row ~= nil, "the mart sells POKé BALLS") then
        for _ = 1, 12 do if Shop.cursor == row then break end L.tap("down") L.wait(4) end
        shot("mart-list")
        L.tap("a")
        L.wait(10)
        L.check(Shop.mode == "buy_qty", "how many? " .. tostring(Shop.mode))
        L.tap("up") L.wait(4) L.tap("up") L.wait(10)
        L.check(Shop.qty == 3, "three chosen: " .. tostring(Shop.qty))
        shot("mart-quantity")
        L.tap("a")
        L.wait(10)
        L.check(Shop.mode == "buy_confirm", "the price is asked: " .. tostring(Shop.mode))
        shot("mart-confirm")
        L.tap("a")
        L.wait(20)
        shot("mart-bought")
        L.tap("a")
        L.wait(10)
        L.check(sess().money == money - 600, ("three POKé BALLS cost ¥600: %d to %d"):format(money, sess().money))
        L.check(Bag.get(sess().bag, ball) == balls + 3, ("the bag holds %d POKé BALLS"):format(Bag.get(sess().bag, ball) or 0))
      end
      for _ = 1, 20 do -- B out of the list and out of the menu
        if not Shop.isOpen() then break end
        L.tap("b")
        L.wait(30)
      end
      talk()
      L.check(not Shop.isOpen() and quiet(), "the mart menu closed")
    end

    -- START > BAG: the POKé BALLS pocket.
    local BagMenu = require("src.ui.game3.bag_menu")
    if startMenu("bag", "start-menu") then
      for _ = 1, 300 do if BagMenu.isOpen() and not Fade.isActive() then break end L.wait(1) end
      L.wait(30)
      shot("bag-items")
      for _ = 1, 6 do
        if BagMenu.currentPocket() == "POKE_BALLS" then break end
        L.tap("right")
        L.wait(40)
      end
      shot("bag-balls")
      local seen
      for _, slot in ipairs(BagMenu.list()) do if slot.id == ctx.item("POKE_BALL") then seen = slot.qty end end
      L.check(BagMenu.isOpen() and BagMenu.currentPocket() == "POKE_BALLS" and seen == balls + 3,
        "the bag screen lists POKé BALL x" .. tostring(seen))
      for _ = 1, 20 do
        if quiet() and not BagMenu.isOpen() and not require("src.ui.game3.start_menu").isOpen() then break end
        L.tap("b")
        L.wait(40)
      end
      L.check(quiet(), "back on the field after the bag")
    end

    -- 5. START > SAVE, twice: the first save of a new game, then one over it.
    local SaveMenu = require("src.ui.game3.save_menu")
    for round = 1, 2 do
      if startMenu("save") then
        for _ = 1, 120 do if SaveMenu.isOpen() then break end L.wait(1) end
        L.wait(20)
        L.check(SaveMenu.isOpen() and SaveMenu._phase == "confirm", "SAVE asks first: " .. tostring(SaveMenu._phase))
        if round == 1 then shot("save-ask") end
        local asked = false
        for _ = 1, 6 do
          if SaveMenu._phase == "saved" or not SaveMenu.isOpen() then break end
          L.tap("a")
          L.wait(30)
          if SaveMenu._phase == "overwrite" and not asked then asked = true; shot("save-overwrite") end
        end
        L.check(SaveMenu._phase == "saved", "the game was saved: " .. tostring(SaveMenu._phase) .. " " .. tostring(SaveMenu._error))
        L.check(asked == (round == 2), round == 1 and "the first save does not ask to overwrite" or "the second save asks to overwrite")
        if round == 1 then shot("save-done") end
        for _ = 1, 10 do
          if quiet() and not SaveMenu.isOpen() and not require("src.ui.game3.start_menu").isOpen() then break end
          L.tap("a")
          L.wait(30)
        end
        L.check(quiet(), "back on the field after saving")
      end
      if round == 1 then walkTo(4, 5) end -- the second save is somewhere else
    end
    local state = describe()
    L.note("saved: " .. state)
    L.note(("wild Pokemon met: %d, beaten: %d, fled from: %d"):format(wild.met, wild.won, wild.fled or 0))
    local f = assert(io.open(stateFile, "w"))
    f:write(state)
    f:close()
    return L.finish()
  end
  ------------------------------------------------------------------ resume
  -- A new launch of the app: CONTINUE on the title screen, and everything is as saved.
  if not L.continueThroughTitle(shot) then return L.finish() end
  ctx = L.tbd().ctx
  if L.tbd().DayNight then L.tbd().DayNight.override = 12 end
  settle()
  local f = io.open(stateFile)
  local saved = f and f:read("*a") or "(the play phase wrote nothing)"
  if f then f:close() end
  L.check(describe() == saved, "position, party, bag and money are what was saved")
  L.note("saved:   " .. saved)
  L.note("resumed: " .. describe())
  shot("resumed")
  -- The world still answers: one step, and the bag.
  L.check(step("down") or step("right") or step("left"), "the player can walk after CONTINUE: " .. where())
  shot("resumed-walked")
  L.finish()
end
