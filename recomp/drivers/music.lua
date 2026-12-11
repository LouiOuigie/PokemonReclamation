-- The two arrangements of New Bark Town's song: PokemonTBD's (GBA instruments) and
-- HeartGold's, switched from START > MUSIC, and kept in the save. Run: recomp/run.sh music
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "music")
  if not L.boot("new") then return L.finish() end
  local Map = require("src.core.game3.map")
  local ModAudio = require("src.core.game3.mod_audio")
  local StartMenu = require("src.ui.game3.start_menu")
  L.tbd().DayNight.override = 12
  pcall(Map.load, nil, game, "FR_NEW_BARK_TOWN", { x = 10, y = 9, facing = "down" })
  L.wait(90)
  L.check(ModAudio.playing() == "TBD_NEW_BARK_TOWN", "first: PokemonTBD's arrangement (" .. tostring(ModAudio.playing()) .. ")")
  L.tap("start")
  L.wait(30)
  local at
  for i, entry in ipairs(StartMenu.ENTRIES) do if entry.id == "tbd_music" then at = i end end
  L.check(at ~= nil and StartMenu.ENTRIES[at].label == "BGM:GBA", "START has the BGM row")
  local rows = {}
  for i, entry in ipairs(StartMenu.ENTRIES) do rows[i] = tostring(entry.label or entry.id) end
  L.check(table.concat(rows, " "):find("POK") ~= nil, "START has the party and Pokedex rows: " .. table.concat(rows, ", "))
  L.shot("start-menu.png")
  for _ = 1, 12 do
    if StartMenu.cursor == at then break end
    L.tap("down"); L.wait(6)
  end
  L.note("cursor on row " .. tostring(StartMenu.cursor) .. " of " .. #StartMenu.ENTRIES .. ", BGM is row " .. tostring(at))
  L.tap("a")
  L.wait(60)
  L.check(ModAudio.playing() == "HGSS_NEW_BARK_TOWN", "after choosing it: HeartGold's arrangement (" .. tostring(ModAudio.playing()) .. ")")
  L.check(not L.busy(), "the menu closed")
  L.finish()
end
