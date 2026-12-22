BurnedTower_1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, BurnedTower_1F_OnLoad
	.byte 0

@ Crystal's pit (10, 9) is plain floor until Silver's battle breaks it open.
BurnedTower_1F_OnLoad::
	call_if_set FLAG_BEAT_BURNED_TOWER_RIVAL, BurnedTower_1F_EventScript_OpenHole
	call_if_unset FLAG_BEAT_BURNED_TOWER_RIVAL, BurnedTower_1F_EventScript_HideLadder
	end

@ The ladder to the basement (7, 15) is plain floor too until then (the project owner, 2026-12-14):
@ Crystal leaves it open, so the beasts, and with them Morty's Gym, could be reached without Silver.
BurnedTower_1F_EventScript_HideLadder::
	setmetatile 7, 15, 0x2E5, FALSE
	return

BurnedTower_1F_EventScript_OpenHole::
	setmetatile 10, 9, 0x2E8, FALSE
	return

@ ---- Silver (Crystal's team, levels +4: docs/adr/0004). Stepping next to him starts it; after
@ the battle the floor gives way and the player falls into the basement. ----
BurnedTower_1F_EventScript_SilverBattle::
	goto_if_set FLAG_BEAT_BURNED_TOWER_RIVAL, BurnedTower_1F_EventScript_End
	lockall
	playse SE_PIN
	applymovement LOCALID_BURNED_TOWER_SILVER, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_BURNED_TOWER_SILVER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, BurnedTower_1F_Movement_WalkLeft
	applymovement LOCALID_BURNED_TOWER_SILVER, BurnedTower_1F_Movement_WalkRight
	waitmovement 0
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	msgbox BurnedTower_1F_Text_BurnedTowerRival_Before
	closemessage
	call_if_eq VAR_JOHTO_STARTER, 0, BurnedTower_1F_EventScript_BattleSilverChikorita
	call_if_eq VAR_JOHTO_STARTER, 1, BurnedTower_1F_EventScript_BattleSilverCyndaquil
	call_if_eq VAR_JOHTO_STARTER, 2, BurnedTower_1F_EventScript_BattleSilverTotodile
	msgbox BurnedTower_1F_Text_BurnedTowerRival_After1
	closemessage
	setflag FLAG_BEAT_BURNED_TOWER_RIVAL
	playse SE_THUNDERSTORM_STOP
	setvar VAR_0x8004, 0
	setvar VAR_0x8005, 3
	setvar VAR_0x8006, 4
	setvar VAR_0x8007, 2
	special ShakeScreen
	delay 40
	call BurnedTower_1F_EventScript_OpenHole
	special DrawWholeMapView
	playse SE_PIN
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox BurnedTower_1F_Text_BurnedTowerRival_After2
	closemessage
	playse SE_FALL
	waitse
	warp MAP_BURNED_TOWER_B1F, 10, 9
	waitstate
	releaseall
	end

BurnedTower_1F_EventScript_BattleSilverChikorita::
	trainerbattle_no_intro TRAINER_SILVER_BURNED_TOWER_CHIKORITA, BurnedTower_1F_Text_BurnedTowerRival_Win
	return

BurnedTower_1F_EventScript_BattleSilverCyndaquil::
	trainerbattle_no_intro TRAINER_SILVER_BURNED_TOWER_CYNDAQUIL, BurnedTower_1F_Text_BurnedTowerRival_Win
	return

BurnedTower_1F_EventScript_BattleSilverTotodile::
	trainerbattle_no_intro TRAINER_SILVER_BURNED_TOWER_TOTODILE, BurnedTower_1F_Text_BurnedTowerRival_Win
	return

@ Later visits: the hole drops you into the basement.
BurnedTower_1F_EventScript_Hole::
	goto_if_unset FLAG_BEAT_BURNED_TOWER_RIVAL, BurnedTower_1F_EventScript_End
	lockall
	playse SE_FALL
	waitse
	warp MAP_BURNED_TOWER_B1F, 10, 9
	waitstate
@ A step trigger with nothing to do must still release: a bare `end` leaves the step unfinished and
@ the trigger fires again every frame (the game freezes). tools/reclamation.py lint checks for it.
BurnedTower_1F_EventScript_End::
	releaseall
	end

BurnedTower_1F_EventScript_Silver::
	msgbox BurnedTower_1F_Text_BurnedTowerRival_Before, MSGBOX_NPC
	end

BurnedTower_1F_EventScript_Eusine::
	msgbox BurnedTower_1F_Text_EusineIntro, MSGBOX_NPC
	end

BurnedTower_1F_EventScript_Morty::
	msgbox BurnedTower_1F_Text_Morty, MSGBOX_NPC
	end

BurnedTower_1F_EventScript_ItemHPUp::
	finditem ITEM_HP_UP
	end

BurnedTower_1F_Movement_WalkLeft::
	walk_left
	step_end

BurnedTower_1F_Movement_WalkRight::
	walk_right
	step_end
