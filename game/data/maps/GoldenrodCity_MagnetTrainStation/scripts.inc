GoldenrodCity_MagnetTrainStation_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, GoldenrodCity_MagnetTrainStation_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, GoldenrodCity_MagnetTrainStation_OnFrame
	.byte 0

GoldenrodCity_MagnetTrainStation_OnTransition::
	goto_if_ne VAR_MAGNET_TRAIN_ARRIVAL, 1, EventScript_Return
	setvar VAR_0x8004, LOCALID_GOLDENROD_STATION_OFFICER
	goto MagnetTrain_EventScript_OfficerByTheTrain

GoldenrodCity_MagnetTrainStation_OnFrame::
	map_script_2 VAR_MAGNET_TRAIN_ARRIVAL, 1, GoldenrodCity_MagnetTrainStation_EventScript_Arrive
	.2byte 0

GoldenrodCity_MagnetTrainStation_EventScript_Arrive::
	lockall
	setvar VAR_0x8004, LOCALID_GOLDENROD_STATION_OFFICER
	call MagnetTrain_EventScript_Alight
	msgbox GoldenrodCity_MagnetTrainStation_Text_Arrived
	releaseall
	end

GoldenrodCity_MagnetTrainStation_EventScript_Officer::
	lock
	faceplayer
	setvar VAR_0x8004, LOCALID_GOLDENROD_STATION_OFFICER
	goto_if_lt VAR_RECLAMATION_SCENE, 6, MagnetTrain_EventScript_NotRunning
	msgbox GoldenrodCity_MagnetTrainStation_Text_Ride, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MagnetTrain_EventScript_ComeAgain
	goto MagnetTrain_EventScript_Board
	end

GoldenrodCity_MagnetTrainStation_EventScript_Gentleman::
	msgbox GoldenrodCity_MagnetTrainStation_Text_Gentleman, MSGBOX_NPC
	end

@ ---- Pokémon Reclamation, the Magnet Train (the project owner, 2026-12-09: the way between KANTO and JOHTO
@ once the credits have rolled, VAR_RECLAMATION_SCENE 6 or more). Crystal's stations: the officer
@ stands in the fence's gate (9,9) and is spoken to from below, (9,10). YES: he steps aside to
@ (8,7), left of the player's way (up to (9,7), right to (11,7)), the player walks to the train's door (11,6) and in, the ride plays (src/magnet_train.c), and the other
@ station's map loads with VAR_MAGNET_TRAIN_ARRIVAL 1: its officer waits by the train, the player
@ walks off and out through the gate, and he goes back to it. There is no PASS: once the
@ train runs, the officer lets the player board. VAR_0x8004 is the station's officer. ----
MagnetTrain_EventScript_NotRunning::
	msgbox MagnetTrain_Text_NotRunning
	release
	end

MagnetTrain_EventScript_ComeAgain::
	msgbox MagnetTrain_Text_ComeAgain
	release
	end

MagnetTrain_EventScript_Board::
	msgbox MagnetTrain_Text_RightThisWay
	closemessage
	applymovement VAR_0x8004, MagnetTrain_Movement_OfficerToTrain
	waitmovement 0
	applymovement LOCALID_PLAYER, MagnetTrain_Movement_PlayerBoards
	waitmovement 0
	playse SE_DING_DONG
	delay 50
	setvar VAR_MAGNET_TRAIN_ARRIVAL, 1
	special QuestLog_CutRecording
	fadescreen FADE_TO_BLACK
	special DoMagnetTrainScene      @ the ride, then the other station
	waitstate
	end

MagnetTrain_EventScript_OfficerByTheTrain::
	setobjectxyperm VAR_0x8004, 8, 7
	setobjectmovementtype VAR_0x8004, MOVEMENT_TYPE_FACE_RIGHT
	end

MagnetTrain_EventScript_Alight::
	applymovement LOCALID_PLAYER, MagnetTrain_Movement_PlayerAlights
	waitmovement 0
	applymovement VAR_0x8004, MagnetTrain_Movement_OfficerToGate
	waitmovement 0
	setobjectxyperm VAR_0x8004, 9, 9
	setobjectmovementtype VAR_0x8004, MOVEMENT_TYPE_FACE_DOWN
	setvar VAR_MAGNET_TRAIN_ARRIVAL, 0
	return

MagnetTrain_Movement_OfficerToTrain::
	walk_up
	walk_up
	walk_left
	face_right
	step_end

MagnetTrain_Movement_PlayerBoards::
	walk_up
	walk_up
	walk_up
	walk_right
	walk_right
	walk_up
	walk_up
	set_invisible
	step_end

MagnetTrain_Movement_PlayerAlights::
	walk_down
	walk_left
	walk_left
	walk_down
	walk_down
	walk_down
	face_up
	step_end

MagnetTrain_Movement_OfficerToGate::
	walk_right
	walk_down
	walk_down
	step_end

MagnetTrain_Text_NotRunning::
    .string "I'm sorry. The MAGNET TRAIN is\n"
    .string "not in service at the moment.$"

MagnetTrain_Text_ComeAgain::
    .string "We hope to see you again!$"

MagnetTrain_Text_RightThisWay::
    .string "Right this way.\n"
    .string "The train is about to leave.$"
