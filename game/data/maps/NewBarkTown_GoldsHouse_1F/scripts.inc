NewBarkTown_GoldsHouse_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, NewBarkTown_GoldsHouse_1F_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, NewBarkTown_GoldsHouse_1F_OnFrame
	.byte 0

@ The first time down the stairs, GOLD is waiting near them.
NewBarkTown_GoldsHouse_1F_OnTransition::
	call_if_eq VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_UPSTAIRS, NewBarkTown_GoldsHouse_1F_EventScript_SetUpMeeting
	end

NewBarkTown_GoldsHouse_1F_EventScript_SetUpMeeting::
	setobjectxyperm LOCALID_GOLDS_HOUSE_GOLD, 5, 2
	setobjectmovementtype LOCALID_GOLDS_HOUSE_GOLD, MOVEMENT_TYPE_FACE_DOWN
	return

NewBarkTown_GoldsHouse_1F_OnFrame::
	map_script_2 VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_UPSTAIRS, NewBarkTown_GoldsHouse_1F_EventScript_MeetGold
	.2byte 0

NewBarkTown_GoldsHouse_1F_EventScript_MeetGold::
	lockall
	playse SE_PIN
	applymovement LOCALID_GOLDS_HOUSE_GOLD, NewBarkTown_GoldsHouse_1F_Movement_GoldToPlayer
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_GoldsHouse_1F_Text_MeetGold
	closemessage
	setvar VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_MET_GOLD
	releaseall
	end

NewBarkTown_GoldsHouse_1F_Movement_GoldToPlayer::
	walk_in_place_faster_right
	emote_exclamation_mark
	delay_16
	delay_16
	walk_right
	walk_right
	walk_right
	walk_right
	step_end

NewBarkTown_GoldsHouse_1F_EventScript_Mom::
	lock
	faceplayer
	goto_if_unset FLAG_HIDE_GOLD_AT_HOME, NewBarkTown_GoldsHouse_1F_EventScript_MomBeforeGoldLeaves
	msgbox NewBarkTown_GoldsHouse_1F_Text_GoldSetOffOnJourney
	release
	end

NewBarkTown_GoldsHouse_1F_EventScript_MomBeforeGoldLeaves::
	msgbox NewBarkTown_GoldsHouse_1F_Text_GoldGetsHisPokemonToday
	release
	end

@ Gold is home until he collects his starter in Elm's lab.
NewBarkTown_GoldsHouse_1F_EventScript_Gold::
	msgbox NewBarkTown_GoldsHouse_1F_Text_GoldAtHome, MSGBOX_NPC
	end

NewBarkTown_GoldsHouse_1F_EventScript_TV::
	msgbox NewBarkTown_GoldsHouse_1F_Text_TV, MSGBOX_SIGN
	end
