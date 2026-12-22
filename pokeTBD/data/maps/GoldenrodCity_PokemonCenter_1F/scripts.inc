GoldenrodCity_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, GoldenrodCity_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	map_script MAP_SCRIPT_ON_FRAME_TABLE, GoldenrodCity_PokemonCenter_1F_OnFrame
	.byte 0

GoldenrodCity_PokemonCenter_1F_OnTransition::
	setrespawn HEAL_LOCATION_GOLDENROD_CITY
	setflag FLAG_TEMP_2
	goto_if_ne VAR_CELEBI_SCENE, 0, EventScript_Return
	goto_if_lt VAR_RECLAMATION_SCENE, 6, EventScript_Return
	setvar VAR_TEMP_1, 1
	end

GoldenrodCity_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse
	release
	end

GoldenrodCity_PokemonCenter_1F_EventScript_VSSeekerAide::
	lock
	faceplayer
	checkitem ITEM_VS_SEEKER
	goto_if_eq VAR_RESULT, TRUE, GoldenrodCity_PokemonCenter_1F_EventScript_VSSeekerAideExplain
	msgbox GoldenrodCity_PokemonCenter_1F_Text_VSSeekerAideGive
	giveitem ITEM_VS_SEEKER
	goto_if_eq VAR_RESULT, FALSE, EventScript_BagIsFull
	setflag FLAG_GOT_VS_SEEKER
	msgbox GoldenrodCity_PokemonCenter_1F_Text_VSSeekerAideAfter
	release
	end

GoldenrodCity_PokemonCenter_1F_EventScript_VSSeekerAideExplain::
	msgbox GoldenrodCity_PokemonCenter_1F_Text_VSSeekerAideExplain
	release
	end

GoldenrodCity_PokemonCenter_1F_EventScript_GameboyKid::
	msgbox GoldenrodCity_PokemonCenter_1F_Text_GameboyKid, MSGBOX_NPC
	end

GoldenrodCity_PokemonCenter_1F_EventScript_Lass::
	msgbox GoldenrodCity_PokemonCenter_1F_Text_Lass, MSGBOX_NPC
	end

@ ---- The GS BALL (the project owner, 2026-12-16) ----
@ Crystal's scene, after the Reclamation's credits: the attendant meets the player at the door.
GoldenrodCity_PokemonCenter_1F_OnFrame::
	map_script_2 VAR_TEMP_1, 1, GoldenrodCity_PokemonCenter_1F_EventScript_GSBall
	.2byte 0

GoldenrodCity_PokemonCenter_1F_EventScript_GSBall::
	setvar VAR_TEMP_1, 0
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_ne VAR_0x8005, 8, EventScript_Return	@ brought in by a white out: the next visit, then
	lockall
	clearflag FLAG_TEMP_2
	playse SE_EXIT
	addobject LOCALID_GOLDENROD_CENTER_ATTENDANT
	applymovement LOCALID_GOLDENROD_CENTER_ATTENDANT, GoldenrodCity_PokemonCenter_1F_Movement_AttendantApproach
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox GoldenrodCity_PokemonCenter_1F_Text_GSBall
	giveitem ITEM_GS_BALL
	goto_if_eq VAR_RESULT, FALSE, GoldenrodCity_PokemonCenter_1F_EventScript_GSBallBagFull
	setvar VAR_CELEBI_SCENE, 1
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox GoldenrodCity_PokemonCenter_1F_Text_GSBallAfter
	goto GoldenrodCity_PokemonCenter_1F_EventScript_AttendantLeaves
	end

GoldenrodCity_PokemonCenter_1F_EventScript_GSBallBagFull::
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox GoldenrodCity_PokemonCenter_1F_Text_GSBallBagFull
GoldenrodCity_PokemonCenter_1F_EventScript_AttendantLeaves::
	closemessage
	applymovement LOCALID_GOLDENROD_CENTER_ATTENDANT, GoldenrodCity_PokemonCenter_1F_Movement_AttendantLeave
	waitmovement 0
	playse SE_EXIT
	removeobject LOCALID_GOLDENROD_CENTER_ATTENDANT
	releaseall
	end

@ From the escalator's foot (2,6) to (7,7), above the player on the mat
GoldenrodCity_PokemonCenter_1F_Movement_AttendantApproach::
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_down
	step_end

GoldenrodCity_PokemonCenter_1F_Movement_AttendantLeave::
	walk_up
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end
