@ The Theft. The player arrives here from the Send-off at Vermilion harbour.
@ Executive Max and two grunts ambush the player; there is no battle.
TheftShip_Cabin_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, TheftShip_Cabin_OnFrame
	.byte 0

TheftShip_Cabin_OnFrame::
	map_script_2 VAR_TEMP_0, 0, TheftShip_Cabin_EventScript_Theft
	.2byte 0

TheftShip_Cabin_EventScript_Theft::
	lockall
	setvar VAR_TEMP_0, 1
	turnobject LOCALID_PLAYER, DIR_NORTH
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox TheftShip_Cabin_Text_NightAtSea
	closemessage
	delay 40
	playse SE_DOOR
	clearflag FLAG_HIDE_THEFT_SHIP_ROCKETS
	addobject LOCALID_THEFT_SHIP_MAX
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	playbgm MUS_ENCOUNTER_ROCKET, 0
	applymovement LOCALID_THEFT_SHIP_MAX, TheftShip_Cabin_Movement_MaxEnter
	waitmovement 0
	addobject LOCALID_THEFT_SHIP_GRUNT_1
	applymovement LOCALID_THEFT_SHIP_GRUNT_1, TheftShip_Cabin_Movement_Grunt1Enter
	waitmovement 0
	addobject LOCALID_THEFT_SHIP_GRUNT_2
	applymovement LOCALID_THEFT_SHIP_GRUNT_2, TheftShip_Cabin_Movement_Grunt2Enter
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox TheftShip_Cabin_Text_MaxIntro
	closemessage
	applymovement LOCALID_THEFT_SHIP_GRUNT_1, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_THEFT_SHIP_GRUNT_2, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	special TheftTakeEverything
	playse SE_M_TAKE_DOWN
	waitse
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox TheftShip_Cabin_Text_TookEverything
	textcolor NPC_TEXT_COLOR_MALE
	msgbox TheftShip_Cabin_Text_MaxLeaving
	closemessage
	fadescreen FADE_TO_BLACK
	fadenewbgm MUS_DUMMY
	setflag FLAG_HIDE_THEFT_SHIP_ROCKETS
	setflag FLAG_HIDE_VERMILION_CITY_PROF_OAK
	delay 60
	setvar VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_SHORE
	warp MAP_NEW_BARK_TOWN, 19, 9
	waitstate
	releaseall
	end

@ Max walks in from the door and stops in front of the player.
TheftShip_Cabin_Movement_MaxEnter::
	walk_down
	step_end

TheftShip_Cabin_Movement_Grunt1Enter::
	walk_left
	walk_down
	walk_in_place_faster_right
	step_end

TheftShip_Cabin_Movement_Grunt2Enter::
	walk_right
	walk_down
	walk_in_place_faster_left
	step_end
