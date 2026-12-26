NewBarkTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, NewBarkTown_OnTransition
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, NewBarkTown_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, NewBarkTown_OnFrame
	.byte 0

@ After the Theft the player washes ashore east of town (src/castaway.c). No music, only the sea.
NewBarkTown_OnTransition::
	call_if_eq VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_SHORE, NewBarkTown_EventScript_SetUpShore
	end

NewBarkTown_EventScript_SetUpShore::
	savebgm MUS_NONE
	setobjectmovementtype LOCALID_NEW_BARK_FISHER, MOVEMENT_TYPE_FACE_LEFT
	return

NewBarkTown_OnWarp::
	map_script_2 VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_SHORE, NewBarkTown_EventScript_Adrift
	.2byte 0

NewBarkTown_EventScript_Adrift::
	setvar VAR_0x8004, CASTAWAY_ADRIFT
	special SetPlayerCastaway
	end

NewBarkTown_OnFrame::
	map_script_2 VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_SHORE, NewBarkTown_EventScript_WashAshore
	.2byte 0

NewBarkTown_EventScript_WashAshore::
	lockall
	playse SE_M_SURF
	special DriftAshore
	waitstate
	delay 80
	playse SE_PIN
	applymovement LOCALID_NEW_BARK_FISHER, NewBarkTown_Movement_FisherSeesPlayer
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_Text_FisherFindsPlayer
	closemessage
	fadescreen FADE_TO_BLACK
	delay 60
	setvar VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_IN_BED
	warpsilent MAP_NEW_BARK_TOWN_GOLDS_HOUSE_2F, 2, 6
	waitstate
	releaseall
	end

NewBarkTown_Movement_FisherSeesPlayer::
	walk_in_place_faster_right
	emote_exclamation_mark
	delay_16
	delay_16
	walk_fast_right
	step_end

NewBarkTown_EventScript_Teacher::
	msgbox NewBarkTown_Text_DangerousWithoutMon, MSGBOX_NPC
	end

NewBarkTown_EventScript_Fisher::
	goto_if_eq VAR_CASTAWAY_SCENE, 0, NewBarkTown_EventScript_FisherElm @ a save from before he found the player
	goto_if_ge VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 2, NewBarkTown_EventScript_FisherElm
	msgbox NewBarkTown_Text_FisherOnYourFeet, MSGBOX_NPC
	end

NewBarkTown_EventScript_FisherElm::
	msgbox NewBarkTown_Text_ElmDiscoveredNewMon, MSGBOX_NPC
	end

NewBarkTown_EventScript_TownSign::
	msgbox NewBarkTown_Text_TownSign, MSGBOX_SIGN
	end

NewBarkTown_EventScript_ElmsLabSign::
	msgbox NewBarkTown_Text_ElmsLabSign, MSGBOX_SIGN
	end

@ Silver watches the lab through the window until he steals the last starter.
NewBarkTown_EventScript_Silver::
	lock
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_Text_SilverSoThisIsTheLab
	closemessage
	faceplayer
	msgbox NewBarkTown_Text_SilverWhatAreYouStaringAt
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceRight
	waitmovement 0
	release
	end

@ Before the player has a starter, the way to Route 29 and its tall grass is closed.
NewBarkTown_EventScript_StopAtWestExit::
	lockall
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox NewBarkTown_Text_NoPokemonTurnBack
	closemessage
	applymovement LOCALID_PLAYER, NewBarkTown_Movement_StepBackEast
	waitmovement 0
	releaseall
	end

NewBarkTown_Movement_StepBackEast::
	walk_right
	step_end

NewBarkTown_EventScript_GoldsHouseSign::
	msgbox NewBarkTown_Text_GoldsHouseSign, MSGBOX_SIGN
	end

NewBarkTown_EventScript_ElmsHouseSign::
	msgbox NewBarkTown_Text_ElmsHouseSign, MSGBOX_SIGN
	end

NewBarkTown_EventScript_NeighborsMailbox::
	msgbox NewBarkTown_Text_NeighborsMailbox, MSGBOX_SIGN
	end
