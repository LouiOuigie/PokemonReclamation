-- A look at the test room: the game is started with no save and no button pressed,
-- as recomp/play.sh starts it the first time. Run: recomp/run.sh room
return function(game)
  local L = dofile(os.getenv("TBD_ROOT") .. "/recomp/drivers/lib.lua")(game, "room")
  if not L.boot("new") then return L.finish() end
  local s = L.session()
  L.check(s.map == L.tbd().ROOM and s.name == "LOUIE" and #s.party == 6 and s.party[1].nickname == "BLAZE",
    "the test room, as LOUIE with the Champion team")
  L.shot("room.png")
  L.finish()
end
