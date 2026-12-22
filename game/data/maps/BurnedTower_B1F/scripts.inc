BurnedTower_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, BurnedTower_B1F_OnTransition
	.byte 0

@ EUSINE comes down only once the beasts have fled (and leaves after you talk to him).
BurnedTower_B1F_OnTransition::
	call_if_unset FLAG_RELEASED_THE_BEASTS, BurnedTower_B1F_EventScript_HideEusine
	end

BurnedTower_B1F_EventScript_HideEusine::
	setflag FLAG_HIDE_BURNED_TOWER_B1F_EUSINE
	return

@ Crystal's beast scene, simplified: RAIKOU, ENTEI and SUICUNE cry one after another, then
@ run off one at a time. This opens Morty's Gym (its old man leaves). Roaming comes later.
BurnedTower_B1F_EventScript_ReleaseTheBeasts::
	goto_if_set FLAG_RELEASED_THE_BEASTS, BurnedTower_B1F_EventScript_End
	lockall
	fadeoutbgm 0              @ pauses the music; fadeinbgm resumes it (fadedefaultbgm would not: same song)
	delay 30
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	playmoncry SPECIES_RAIKOU, CRY_MODE_NORMAL
	waitmoncry
	delay 15
	playmoncry SPECIES_ENTEI, CRY_MODE_NORMAL
	waitmoncry
	delay 15
	playmoncry SPECIES_SUICUNE, CRY_MODE_NORMAL
	waitmoncry
	delay 30
	playse SE_WARP_OUT
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	applymovement LOCALID_BURNED_TOWER_RAIKOU, BurnedTower_B1F_Movement_RunLeft
	waitmovement LOCALID_BURNED_TOWER_RAIKOU
	removeobject LOCALID_BURNED_TOWER_RAIKOU
	delay 10
	playse SE_WARP_OUT
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	applymovement LOCALID_BURNED_TOWER_ENTEI, BurnedTower_B1F_Movement_RunRight
	waitmovement LOCALID_BURNED_TOWER_ENTEI
	removeobject LOCALID_BURNED_TOWER_ENTEI
	delay 20
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	playmoncry SPECIES_SUICUNE, CRY_MODE_NORMAL
	waitmoncry
	delay 20
	playse SE_WARP_OUT
	applymovement LOCALID_BURNED_TOWER_SUICUNE, BurnedTower_B1F_Movement_RunUp
	waitmovement LOCALID_BURNED_TOWER_SUICUNE
	removeobject LOCALID_BURNED_TOWER_SUICUNE
	setflag FLAG_RELEASED_THE_BEASTS
	special InitRoamer               @ RAIKOU and ENTEI roam Johto from now on (roamer.c)
	clearflag FLAG_HIDE_BURNED_TOWER_B1F_EUSINE
	addobject LOCALID_BURNED_TOWER_B1F_EUSINE
	setvar VAR_TEMP_1, 1
	fadeinbgm 0
@ A step trigger with nothing to do must still release: a bare `end` leaves the step unfinished and
@ the trigger fires again every frame (the game freezes). tools/reclamation.py lint checks for it.
BurnedTower_B1F_EventScript_End::
	releaseall
	end

BurnedTower_B1F_EventScript_Eusine::
	lock
	faceplayer
	msgbox BurnedTower_B1F_Text_Eusine
	closemessage
	fadescreen FADE_TO_BLACK
	playse SE_EXIT
	removeobject LOCALID_BURNED_TOWER_B1F_EUSINE
	fadescreen FADE_FROM_BLACK
	setflag FLAG_HIDE_BURNED_TOWER_B1F_EUSINE
	release
	end

@ Crystal's TM ENDURE; FireRed has no Endure TM, so this is FireRed's TM20 (SAFEGUARD).
BurnedTower_B1F_EventScript_ItemTM20::
	finditem ITEM_TM20
	end

BurnedTower_B1F_Movement_RunLeft::
	jump_2_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	step_end

BurnedTower_B1F_Movement_RunRight::
	jump_2_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	step_end

BurnedTower_B1F_Movement_RunUp::
	jump_2_up
	walk_faster_up
	walk_faster_up
	step_end
