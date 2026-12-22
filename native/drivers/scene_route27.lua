-- scene: route27-fisher (the Route 27 fisherman's welcome)
-- Starts: scenario route27 (New Bark Town, east shore). Surfs east onto Route 27 by button
-- presses, lands on its west shore and steps onto a trigger cell.
-- Covers: the jump ashore starting nothing (as on the GBA), the first step on land (to
-- 19,10) starting the scene, both texts in order, the scene not repeating, his ordinary
-- speech afterwards; then, in a second new game, the step south (18,11), where he walks
-- down and two left instead.
-- Does not cover: the three other trigger cells (the same script with another walk).
-- Run: tools/native.py run scene_route27     pictures: tools/native.py sheet .tbd/native/scene_route27
local root = os.getenv("TBD_ROOT")

return function(game)
  local L = dofile(root .. "/native/drivers/lib.lua")(game, "scene_route27")
  local Player = require("src.core.game3.player")
  local Objects = require("src.core.game3.objects")
  local FISHER = 9 -- LOCALID_ROUTE27_FISHER
  if not L.startScenario("route27") then return L.finish() end
  local ctx = L.tbd().ctx

  local function fisher() local eo = Objects.find(FISHER) return eo and ("%d,%d %s"):format(eo.cellX, eo.cellY, tostring(eo.facing)) end

  -- New Bark Town's east shore to Route 27's water, by SURF.
  local function surfToRoute27(tag)
    L.walkToWall("right")
    L.face("right")
    L.tap("a")
    L.untilText("SURF", "a", 600)
    L.shot(tag .. "1-surf-question.png")
    L.through(function() return not L.busy() end, "a")
    for _ = 1, 40 do
      if L.session().map ~= "FR_NEW_BARK_TOWN" then break end
      L.step("right")
    end
    L.settle()
    return L.check(L.session().map == "FR_ROUTE_27", "surfed east from New Bark Town onto Route 27: " .. L.where())
  end

  ---------------------------------------------------------------- the shore cell
  -- FireRed runs no trigger for the jump ashore (pokeTBD's comment on these scripts): the
  -- scene starts with the first step on land, here from 18,10 east to 19,10.
  if not surfToRoute27("0") then return L.finish() end
  L.check(ctx.var("VAR_MAP_SCENE_ROUTE27") == 0, "the fisherman has not spoken yet")
  L.lines()
  local how = L.goTo(18, 10)
  L.settle()
  L.check(how == "there" and not L.event() and not Player.surfing, "jumping ashore at 18,10 starts nothing yet: " .. tostring(how) .. " at " .. L.where())
  L.shot("02-ashore.png")
  L.step("right")
  L.check(L.event() and Player.cellX == 19, "the first step on land (to 19,10) starts the scene: " .. L.where())
  L.untilText("Hey!", "a", 900)
  L.shot("03-hey.png")
  L.check(fisher() == "20,10 left" and Player.facing == "right",
    "he turned, was startled and walked one step left to the player, who faces him: fisher " .. tostring(fisher()) .. ", player " .. tostring(Player.facing))
  L.untilText("first step into", "a")
  L.shot("04-first-step.png")
  L.untilText("welcome home", "a")
  L.shot("05-welcome-home.png")
  L.through(function() return not L.busy() end, "a")
  L.saidInOrder(L.lines(), { "Hey!", "Do you know what you just did?", "You've taken your first step into KANTO.",
    "…Huh? You're from KANTO?", "Then welcome home, I guess!" }, "his welcome, word for word and in order")
  L.check(ctx.var("VAR_MAP_SCENE_ROUTE27") == 1, "VAR_MAP_SCENE_ROUTE27 is 1")
  L.shot("06-after.png")
  -- once only
  L.step("down")
  L.step("left")
  L.step("up")
  L.settle()
  L.check(not L.event() and #L.lines() == 0, "walking over the other trigger cells starts nothing: " .. L.where())
  -- talking to him: the speech without the Hey
  local eo = Objects.find(FISHER)
  L.goTo(eo.cellX - 1, eo.cellY)
  L.face("right")
  L.tap("a")
  L.untilText("Do you know", "a", 600)
  L.shot("07-talk.png")
  L.through(function() return not L.busy() end, "a")
  local lines = L.lines()
  L.check(L.said(lines, "Then welcome home, I guess!") and not L.said(lines, "Hey!"), "spoken to, he says the speech without the Hey")

  ---------------------------------------------------------------- the cell south of the shore
  L.restartScenario("route27")
  if not surfToRoute27("1") then return L.finish() end
  L.lines()
  L.goTo(18, 10)
  L.settle()
  L.step("down")
  L.check(L.event() and Player.cellX == 18 and Player.cellY == 11, "stepping south from the shore (to 18,11) starts the scene: " .. L.where())
  L.untilText("Hey!", "a", 900)
  L.shot("12-hey-south.png")
  L.check(fisher() == "19,11 left" and Player.facing == "right", "he walked down and two left: fisher " .. tostring(fisher()))
  L.through(function() return not L.busy() end, "a")
  L.saidInOrder(L.lines(), { "Hey!", "Do you know what you just did?", "Then welcome home, I guess!" }, "the same welcome from the south cell")
  L.check(ctx.var("VAR_MAP_SCENE_ROUTE27") == 1, "VAR_MAP_SCENE_ROUTE27 is 1 again")
  L.shot("13-after-south.png")
  L.finish()
end
