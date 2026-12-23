# trial-golden-edge: a trial build, not in the game

```diff
diff --git a/game/data/maps/OlivineLighthouse_2F/map.json b/game/data/maps/OlivineLighthouse_2F/map.json
index c5632b5b8..33faf7a46 100644
--- a/game/data/maps/OlivineLighthouse_2F/map.json
+++ b/game/data/maps/OlivineLighthouse_2F/map.json
@@ -10,7 +10,7 @@
   "allow_cycling": false,
   "allow_escaping": true,
   "allow_running": true,
-  "show_map_name": false,
+  "show_map_name": true,
   "floor_number": 2,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
diff --git a/game/data/maps/OlivineLighthouse_3F/map.json b/game/data/maps/OlivineLighthouse_3F/map.json
index a622b1aa2..9cc017cdc 100644
--- a/game/data/maps/OlivineLighthouse_3F/map.json
+++ b/game/data/maps/OlivineLighthouse_3F/map.json
@@ -10,7 +10,7 @@
   "allow_cycling": false,
   "allow_escaping": true,
   "allow_running": true,
-  "show_map_name": false,
+  "show_map_name": true,
   "floor_number": 3,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
diff --git a/game/data/maps/OlivineLighthouse_4F/map.json b/game/data/maps/OlivineLighthouse_4F/map.json
index 06a6208e7..c24a68b7c 100644
--- a/game/data/maps/OlivineLighthouse_4F/map.json
+++ b/game/data/maps/OlivineLighthouse_4F/map.json
@@ -10,7 +10,7 @@
   "allow_cycling": false,
   "allow_escaping": true,
   "allow_running": true,
-  "show_map_name": false,
+  "show_map_name": true,
   "floor_number": 4,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
diff --git a/game/data/maps/OlivineLighthouse_5F/map.json b/game/data/maps/OlivineLighthouse_5F/map.json
index 13c0e5f0b..535b5f0e1 100644
--- a/game/data/maps/OlivineLighthouse_5F/map.json
+++ b/game/data/maps/OlivineLighthouse_5F/map.json
@@ -10,7 +10,7 @@
   "allow_cycling": false,
   "allow_escaping": true,
   "allow_running": true,
-  "show_map_name": false,
+  "show_map_name": true,
   "floor_number": 5,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
diff --git a/game/data/maps/OlivineLighthouse_6F/map.json b/game/data/maps/OlivineLighthouse_6F/map.json
index fc31efbdd..63efba592 100644
--- a/game/data/maps/OlivineLighthouse_6F/map.json
+++ b/game/data/maps/OlivineLighthouse_6F/map.json
@@ -10,7 +10,7 @@
   "allow_cycling": false,
   "allow_escaping": true,
   "allow_running": true,
-  "show_map_name": false,
+  "show_map_name": true,
   "floor_number": 6,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
diff --git a/game/data/maps/TinTower_1F/map.json b/game/data/maps/TinTower_1F/map.json
index 66f6ee6d4..94eb82078 100644
--- a/game/data/maps/TinTower_1F/map.json
+++ b/game/data/maps/TinTower_1F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": false,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 1,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_1F/text.inc b/game/data/maps/TinTower_1F/text.inc
index 2249f0533..5b6926c2c 100644
--- a/game/data/maps/TinTower_1F/text.inc
+++ b/game/data/maps/TinTower_1F/text.inc
@@ -46,6 +46,6 @@ TinTower_1F_Text_Sage2Wing::
 
 TinTower_1F_Text_Sage3Wing::
 	.string "The way up is open. Mind the gaps\n"
-	.string "in the floor: they can be leapt\l"
-	.string "in one direction only.\p"
+	.string "in the floor. Leap only from the\l"
+	.string "side with the golden edge.\p"
 	.string "Now, go.$"
diff --git a/game/data/maps/TinTower_2F/map.json b/game/data/maps/TinTower_2F/map.json
index 9cb6e50f8..87aa60519 100644
--- a/game/data/maps/TinTower_2F/map.json
+++ b/game/data/maps/TinTower_2F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 2,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [],
diff --git a/game/data/maps/TinTower_3F/map.json b/game/data/maps/TinTower_3F/map.json
index f9c2e173e..b5aa74df6 100644
--- a/game/data/maps/TinTower_3F/map.json
+++ b/game/data/maps/TinTower_3F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 3,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_4F/map.json b/game/data/maps/TinTower_4F/map.json
index e69b682cc..760c3f592 100644
--- a/game/data/maps/TinTower_4F/map.json
+++ b/game/data/maps/TinTower_4F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 4,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_5F/map.json b/game/data/maps/TinTower_5F/map.json
index 59e16a024..3c6d5ae8b 100644
--- a/game/data/maps/TinTower_5F/map.json
+++ b/game/data/maps/TinTower_5F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 5,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_6F/map.json b/game/data/maps/TinTower_6F/map.json
index 841e4ff77..90bfb6410 100644
--- a/game/data/maps/TinTower_6F/map.json
+++ b/game/data/maps/TinTower_6F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 6,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_7F/map.json b/game/data/maps/TinTower_7F/map.json
index 171f0b9b1..ccd5c67ad 100644
--- a/game/data/maps/TinTower_7F/map.json
+++ b/game/data/maps/TinTower_7F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 7,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_8F/map.json b/game/data/maps/TinTower_8F/map.json
index 51faf5f1c..d62af3d4b 100644
--- a/game/data/maps/TinTower_8F/map.json
+++ b/game/data/maps/TinTower_8F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 8,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_9F/map.json b/game/data/maps/TinTower_9F/map.json
index 25cf202e2..8bc9a1d08 100644
--- a/game/data/maps/TinTower_9F/map.json
+++ b/game/data/maps/TinTower_9F/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 9,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
diff --git a/game/data/maps/TinTower_Roof/map.json b/game/data/maps/TinTower_Roof/map.json
index 41fe7701d..f50302341 100644
--- a/game/data/maps/TinTower_Roof/map.json
+++ b/game/data/maps/TinTower_Roof/map.json
@@ -11,7 +11,7 @@
   "allow_escaping": true,
   "allow_running": true,
   "show_map_name": true,
-  "floor_number": 0,
+  "floor_number": 127,
   "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
   "connections": null,
   "object_events": [
```
