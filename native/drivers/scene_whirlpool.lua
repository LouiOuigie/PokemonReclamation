-- scene: whirlpool (HM09 on the field: Route 41's whirlpool before the Whirl Islands)
-- Starts: scenario whirlislands (POLIWRATH knows WHIRLPOOL, the GLACIERBADGE), placed on the
-- islet's shore west of the north whirlpool at Route 41 (15,12); from there everything is played:
-- SURF, the A press, the START menu and the party menu.
-- Covers: both refusals (no badge, no Pokemon that knows it) by A and from the party menu, NO,
-- calming it with A and from the party menu, surfing through, the whirlpool back after the map
-- is loaded again, the party menu away from a whirlpool.
-- Does not cover: Lance handing over HM09 (scene_lake_hideout), the other three whirlpools.
-- Run: tools/native.py run scene_whirlpool    pictures: tools/native.py sheet .tbd/native/scene_whirlpool
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_whirlpool")
  local Map = require("src.core.game3.map")
  local Player = require("src.core.game3.player")
  local Collision = require("src.core.game3.collision")
  local Message = require("src.ui.game3.message")
  local Choice = require("src.ui.game3.choice")
  local StartMenu = require("src.ui.game3.start_menu")
  local PartyMenu = require("src.ui.game3.party_menu")
  local ShowMon = require("src.core.game3.field_move_show_mon")
  local Flags = require("src.core.game3.scripting.flags")
  local Space = require("src.core.game3.scripting.space")
  if not L.startScenario("whirlislands") then return L.finish() end
  local ctx = L.tbd().ctx
  local WHIRLPOOL = ctx.move("WHIRLPOOL")
  local shots = 0
  local function shot(name) shots = shots + 1; L.shot(("%02d-%s.png"):format(shots, name)) end

  -- Route 41, with its swimmers beaten: they are not what is tested here.
  local POOL = { x = 22, y = 12 }
  for name, id in pairs(ctx.C.trainers) do
    if name:find("SWIMMER", 1, true) then Flags.setTrainerDefeated(Space.store, id, true) end
  end
  local function route41(x, y, facing)
    Map.load(nil, game, "FR_ROUTE_41", { x = x, y = y, facing = facing })
    L.wait(60)
  end
  route41(15, 12, "right")
  L.check(Collision.behavior(POOL.x, POOL.y) == 0x14, "a whirlpool at 22,12")
  L.settle()
  shot("shore")

  L.tap("a")
  L.untilText("SURF", "a", 600)
  shot("surf-question")
  L.through(function() return Player.surfing end, "a", 1800)
  L.check(Player.surfing, "SURF from the shore")
  L.check(L.goTo(22, 13) == "there", "surfed up to the whirlpool")
  L.face("up")
  L.settle()
  shot("at-whirlpool")
  L.lines()

  local function blocked(label)
    L.step("up")
    L.check(Player.cellX == 22 and Player.cellY == 13, label .. ": the whirlpool is in the way (" .. L.where() .. ")")
    L.face("up")
  end
  blocked("before")

  ---------------------------------------------------------------- the party menu, by buttons
  local function knows(m)
    for i, mv in ipairs(m.moves) do
      if tonumber(type(mv) == "table" and mv.id or mv) == WHIRLPOOL then return i end
    end
  end
  local lead -- the Pokemon that knows WHIRLPOOL
  for i, m in ipairs(L.session().party) do if knows(m) then lead = i end end
  L.check(lead ~= nil, "a party Pokemon knows WHIRLPOOL")
  local function labels()
    local out = {}
    for i, a in ipairs(PartyMenu.ACTIONS or {}) do out[i] = type(a) == "table" and a.label or tostring(a) end
    return out
  end
  local function openActions()
    L.tap("start")
    for _ = 1, 60 do if StartMenu.isOpen() then break end L.wait(1) end
    local row
    for i, e in ipairs(StartMenu.ENTRIES or {}) do if e.id == "pokemon" then row = i end end
    if not L.check(StartMenu.isOpen() and row ~= nil, "START has POKEMON") then return end
    for _ = 1, 12 do
      if StartMenu.cursor == row then break end
      L.tap(StartMenu.cursor < row and "down" or "up")
      L.wait(4)
    end
    L.tap("a")
    for _ = 1, 120 do if PartyMenu.open then break end L.wait(1) end
    L.wait(40)
    for _ = 1, 12 do
      if PartyMenu.cursor == lead then break end
      L.tap("down")
      L.wait(6)
    end
    L.tap("a")
    L.wait(20)
    L.check(PartyMenu.mode == "action", "the party menu's actions are up")
  end
  -- Picks WHIRLPOOL in the open action list; false when the row is not there.
  local function pick(tag)
    local row
    for i, label in ipairs(labels()) do if label == "WHIRLPOOL" then row = i end end
    if not row then return false end
    for _ = 1, 12 do
      if PartyMenu.actionCursor == row then break end
      L.tap("down")
      L.wait(4)
    end
    L.wait(10)
    shot(tag .. "-row")
    L.tap("a")
    L.wait(6)
    return true
  end
  local function closeMenus()
    for _ = 1, 20 do
      if not PartyMenu.open and not StartMenu.isOpen() then break end
      L.tap("b")
      L.wait(30)
    end
    L.settle()
    L.check(not PartyMenu.open and not StartMenu.isOpen(), "the menus closed")
  end
  local function menuSays(needle, tag)
    L.wait(60)
    local text = tostring(PartyMenu._messageText or ""):gsub("\n", " ")
    shot(tag)
    L.check(PartyMenu.mode == "message" and text:find(needle, 1, true) ~= nil,
      tag .. ": the party menu says '" .. needle .. "' (" .. PartyMenu.mode .. ": " .. text .. ")")
  end

  local function pressA(tag, needles)
    L.lines()
    L.tap("a")
    L.wait(10)
    L.untilText(needles[#needles], "a", 900)
    L.wait(4)
    shot(tag)
    L.through(function() return not Message.isOpen() end, "b", 1800)
    L.saidInOrder(L.lines(), needles, tag)
    L.check(Collision.behavior(POOL.x, POOL.y) == 0x14, tag .. ": the whirlpool is still there")
    L.settle()
  end

  ---------------------------------------------------------------- refusals
  local REFUSE = { "It's a vicious WHIRLPOOL!", "may be able to pass it." }
  ctx.setFlag("FLAG_JOHTO_BADGE07_GET", false)
  pressA("no-badge-a", REFUSE)
  openActions()
  L.check(pick("no-badge"), "no badge: the party menu still lists WHIRLPOOL")
  menuSays("new BADGE", "no-badge-menu")
  closeMenus()
  ctx.setFlag("FLAG_JOHTO_BADGE07_GET", true)

  local mon = L.session().party[lead]
  local index = knows(mon)
  local kept = mon.moves[index]
  mon.moves[index] = type(kept) == "table" and { id = 55, pp = 25 } or 55
  pressA("no-move-a", REFUSE)
  openActions()
  L.check(not pick("no-move"), "no WHIRLPOOL move: the party menu has no WHIRLPOOL")
  shot("no-move-menu")
  closeMenus()
  mon.moves[index] = kept

  ---------------------------------------------------------------- NO, then YES by A
  local function ask()
    L.lines()
    L.tap("a")
    L.wait(10)
    L.untilText("Want to use WHIRLPOOL?", "a", 900)
    for _ = 1, 300 do if Choice.isOpen() then break end L.wait(1) end
    L.wait(10)
  end
  ask()
  shot("question")
  L.check(Choice.isOpen(), "YES/NO is asked")
  L.tap("b")
  L.settle()
  L.check(Collision.behavior(POOL.x, POOL.y) == 0x14, "NO: the whirlpool stays")
  blocked("after NO")

  ask()
  L.tap("a") -- YES
  L.untilText("used WHIRLPOOL", "a", 900)
  shot("used")
  local showed = false
  L.through(function()
    if ShowMon.isActive() and not showed then showed = true; L.wait(30) shot("show-mon") end
    return showed and Collision.behavior(POOL.x, POOL.y) ~= 0x14 and not (Space.vm and Space.vm:isRunning())
  end, "a", 2400)
  L.check(showed, "the Pokemon's picture flashed up")
  L.saidInOrder(L.lines(), { "It's a vicious WHIRLPOOL!", "Want to use WHIRLPOOL?", "used WHIRLPOOL" }, "by A")
  L.settle()
  shot("calmed")
  L.check(Collision.behavior(POOL.x, POOL.y) ~= 0x14, "the whirlpool is calmed")
  L.walk("up", 3)
  L.check(Player.cellY == 10 and Player.surfing, "surfed through it (" .. L.where() .. ")")
  shot("through")

  ---------------------------------------------------------------- it comes back; the party menu
  route41(15, 12, "right")
  Player.surfing = false
  L.check(Collision.behavior(POOL.x, POOL.y) == 0x14, "the whirlpool is back after the map is loaded again")
  openActions()
  L.check(pick("on-land"), "on land: WHIRLPOOL is listed")
  menuSays("that here", "on-land-menu")
  closeMenus()
  L.tap("a")
  L.through(function() return Player.surfing end, "a", 1800)
  L.check(L.goTo(22, 13) == "there", "surfed up to the whirlpool again")
  L.face("down")
  L.settle()
  openActions()
  L.check(pick("not-facing"), "surfing, not facing it: WHIRLPOOL is listed")
  menuSays("that here", "not-facing-menu")
  closeMenus()
  L.face("up")
  openActions()
  showed = false
  L.check(pick("facing"), "facing it: WHIRLPOOL is listed")
  L.check(not PartyMenu.open, "the party menu closed")
  for _ = 1, 600 do
    if ShowMon.isActive() and not showed then showed = true; L.wait(30) shot("menu-show-mon") end
    if showed and Collision.behavior(POOL.x, POOL.y) ~= 0x14 then break end
    L.wait(1)
  end
  L.check(showed and Collision.behavior(POOL.x, POOL.y) ~= 0x14, "the party menu's WHIRLPOOL calmed it")
  L.settle()
  L.check(not StartMenu.isOpen(), "back on the field")
  shot("menu-calmed")
  L.walk("up", 3)
  L.check(Player.cellY == 10, "surfed through again (" .. L.where() .. ")")
  shot("menu-through")
  L.finish()
end
