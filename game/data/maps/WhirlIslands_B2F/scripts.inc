WhirlIslands_B2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, WhirlIslands_B2F_OnTransition
	.byte 0

WhirlIslands_B2F_OnTransition::
	setflag FLAG_TEMP_1            @ Sabrina is seen only in her scene
	end

@ Pokémon Reclamation (the project owner, 2026-12-06): the first time the player reaches the landing in
@ front of Lugia's chamber, Sabrina comes out of it. Since the player beat her she has travelled to
@ sharpen her powers and was drawn here; she talks, then teleports away. Lugia is her ace in the
@ Kanto Gym rematches later (not built yet); the player can still catch this one.
WhirlIslands_B2F_EventScript_Sabrina::
	lockall
	getplayerxy VAR_0x8004, VAR_0x8005
	clearflag FLAG_TEMP_1
	addobject LOCALID_WHIRL_ISLANDS_SABRINA
	call_if_ne VAR_0x8004, 7, WhirlIslands_B2F_EventScript_SabrinaStepsOut
	call_if_ne VAR_0x8005, 26, WhirlIslands_B2F_EventScript_SabrinaStepsOutIfFree
	playse SE_PIN
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	call WhirlIslands_B2F_EventScript_FaceEachOther
	msgbox WhirlIslands_B2F_Text_Sabrina, MSGBOX_DEFAULT
	closemessage
	playse SE_WARP_OUT
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_WHIRL_ISLANDS_SABRINA
	setflag FLAG_TEMP_1
	setvar VAR_MAP_SCENE_WHIRL_ISLANDS_B2F, 1
	delay 30
	fadescreen FADE_FROM_BLACK
	msgbox WhirlIslands_B2F_Text_SabrinaGone, MSGBOX_DEFAULT
	releaseall
	end

@ She walks out of the opening onto the landing, unless the player stands right in front of it.
WhirlIslands_B2F_EventScript_SabrinaStepsOut::
	applymovement LOCALID_WHIRL_ISLANDS_SABRINA, WhirlIslands_B2F_Movement_StepOut
	waitmovement 0
	return

WhirlIslands_B2F_EventScript_SabrinaStepsOutIfFree::
	goto_if_ne VAR_0x8004, 7, EventScript_Return    @ she has already stepped out
	goto WhirlIslands_B2F_EventScript_SabrinaStepsOut

@ Beside her on the landing's top row: face sideways; anywhere else: the player faces up, she down.
WhirlIslands_B2F_EventScript_FaceEachOther::
	goto_if_ne VAR_0x8005, 26, WhirlIslands_B2F_EventScript_FaceUpDown
	goto_if_eq VAR_0x8004, 7, WhirlIslands_B2F_EventScript_FaceUpDown
	goto_if_gt VAR_0x8004, 7, WhirlIslands_B2F_EventScript_PlayerEastOfHer
	applymovement OBJ_EVENT_ID_PLAYER, WhirlIslands_B2F_Movement_FaceRight
	applymovement LOCALID_WHIRL_ISLANDS_SABRINA, WhirlIslands_B2F_Movement_FaceLeft
	waitmovement 0
	return

WhirlIslands_B2F_EventScript_PlayerEastOfHer::
	applymovement OBJ_EVENT_ID_PLAYER, WhirlIslands_B2F_Movement_FaceLeft
	applymovement LOCALID_WHIRL_ISLANDS_SABRINA, WhirlIslands_B2F_Movement_FaceRight
	waitmovement 0
	return

WhirlIslands_B2F_EventScript_FaceUpDown::
	applymovement OBJ_EVENT_ID_PLAYER, WhirlIslands_B2F_Movement_FaceUp
	applymovement LOCALID_WHIRL_ISLANDS_SABRINA, WhirlIslands_B2F_Movement_FaceDown
	waitmovement 0
	return

WhirlIslands_B2F_Movement_StepOut:
	walk_down
	step_end

WhirlIslands_B2F_Movement_FaceUp:
	face_up
	step_end

WhirlIslands_B2F_Movement_FaceDown:
	face_down
	step_end

WhirlIslands_B2F_Movement_FaceLeft:
	face_left
	step_end

WhirlIslands_B2F_Movement_FaceRight:
	face_right
	step_end
