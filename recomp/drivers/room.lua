-- A look at the test room: the game is started with no save and no button pressed,
-- as recomp/play.sh starts it the first time. Run: recomp/run.sh room
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "room")
  if not L.boot("new") then return L.finish() end
  local s = L.session()
  L.check(s.map == L.tbd().ROOM and s.name == "LOUIE" and #s.party == 6 and s.party[1].nickname == "BLAZE",
    "the test room, as LOUIE with the Champion team")
  -- START must offer the party: the Theft takes "the party you carry", so the player has to
  -- be able to open it. (Until 2026-12-11 the story flags were set before the engine could keep
  -- them, and START had no POKeMON row.)
  local StartMenu = require("src.ui.game3.start_menu")
  L.tap("start")
  L.wait(30)
  local rows = {}
  for i, entry in ipairs(StartMenu.ENTRIES) do rows[i] = tostring(entry.label or entry.id) end
  L.check(table.concat(rows, " "):find("POKéMON", 1, true) ~= nil, "START offers the party: " .. table.concat(rows, ", "))
  L.shot("start.png")
  L.tap("b")
  L.wait(20)
  L.shot("room.png")
  L.finish()
end
