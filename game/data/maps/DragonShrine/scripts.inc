DragonShrine_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, DragonShrine_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, DragonShrine_OnFrame
	.byte 0

@ Pokémon Reclamation: Crystal's test for the RISINGBADGE. Beaten, CLAIR sends the player here; the first time
@ in, the elder asks five questions (a wrong answer is asked again, and costs the DRATINI its
@ EXTREMESPEED), then CLAIR comes in and hands over the badge. The DRATINI is given on the next visit,
@ as in Crystal (FLAG_TEMP_1: the test was taken on this visit). Level 30: Crystal's 15 plus the
@ Johto level bonus (ADR 0004). Clair's TM02 is given back at the Gym, not in the Den.
DragonShrine_OnTransition::
	setflag FLAG_HIDE_DRAGON_SHRINE_CLAIR
	end

DragonShrine_OnFrame::
	map_script_2 VAR_MAP_SCENE_DRAGON_SHRINE, 0, DragonShrine_EventScript_Test
	.2byte 0

DragonShrine_EventScript_Test::
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, DragonShrine_Movement_PlayerWalksIn
	waitmovement 0
	applymovement LOCALID_DRAGON_SHRINE_ELDER, DragonShrine_Movement_StepDown
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox DragonShrine_Text_ElderGreeting
DragonShrine_EventScript_Question1::
	message DragonShrine_Text_Question1
	waitmessage
	multichoice 18, 6, MULTICHOICE_DRAGON_QUIZ_1, TRUE
	goto_if_eq VAR_RESULT, 1, DragonShrine_EventScript_Wrong1
	msgbox DragonShrine_Text_RightAnswer
DragonShrine_EventScript_Question2::
	message DragonShrine_Text_Question2
	waitmessage
	multichoice 18, 6, MULTICHOICE_DRAGON_QUIZ_2, TRUE
	goto_if_eq VAR_RESULT, 2, DragonShrine_EventScript_Wrong2
	msgbox DragonShrine_Text_RightAnswer
DragonShrine_EventScript_Question3::
	message DragonShrine_Text_Question3
	waitmessage
	multichoice 15, 6, MULTICHOICE_DRAGON_QUIZ_3, TRUE
	goto_if_eq VAR_RESULT, 0, DragonShrine_EventScript_Wrong3
	msgbox DragonShrine_Text_RightAnswer
DragonShrine_EventScript_Question4::
	message DragonShrine_Text_Question4
	waitmessage
	multichoice 18, 6, MULTICHOICE_DRAGON_QUIZ_4, TRUE
	goto_if_eq VAR_RESULT, 1, DragonShrine_EventScript_Wrong4
	msgbox DragonShrine_Text_RightAnswer
DragonShrine_EventScript_Question5::
	message DragonShrine_Text_Question5
	waitmessage
	multichoice 20, 6, MULTICHOICE_DRAGON_QUIZ_5, TRUE
	goto_if_ne VAR_RESULT, 1, DragonShrine_EventScript_Wrong5
	goto DragonShrine_EventScript_Passed

DragonShrine_EventScript_Wrong1::
	call DragonShrine_EventScript_Wrong
	goto DragonShrine_EventScript_Question1

DragonShrine_EventScript_Wrong2::
	call DragonShrine_EventScript_Wrong
	goto DragonShrine_EventScript_Question2

DragonShrine_EventScript_Wrong3::
	call DragonShrine_EventScript_Wrong
	goto DragonShrine_EventScript_Question3

DragonShrine_EventScript_Wrong4::
	call DragonShrine_EventScript_Wrong
	goto DragonShrine_EventScript_Question4

DragonShrine_EventScript_Wrong5::
	call DragonShrine_EventScript_Wrong
	goto DragonShrine_EventScript_Question5

DragonShrine_EventScript_Wrong::
	closemessage
	turnobject LOCALID_DRAGON_SHRINE_ELDER, DIR_WEST
	msgbox DragonShrine_Text_WrongAnswer1
	closemessage
	turnobject LOCALID_DRAGON_SHRINE_ELDER, DIR_SOUTH
	msgbox DragonShrine_Text_WrongAnswer2
	closemessage
	setflag FLAG_ANSWERED_DRAGON_QUIZ_WRONG
	return

DragonShrine_EventScript_Passed::
	msgbox DragonShrine_Text_PassedTest
	closemessage
	playse SE_EXIT
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	clearflag FLAG_HIDE_DRAGON_SHRINE_CLAIR
	addobject LOCALID_DRAGON_SHRINE_CLAIR
	waitse
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	delay 30
	applymovement LOCALID_DRAGON_SHRINE_CLAIR, DragonShrine_Movement_ClairWalksIn
	waitmovement 0
	turnobject LOCALID_DRAGON_SHRINE_CLAIR, DIR_EAST
	turnobject OBJ_EVENT_ID_PLAYER, DIR_WEST
	turnobject LOCALID_DRAGON_SHRINE_ELDER, DIR_WEST
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox DragonShrine_Text_ClairYouPassed
	closemessage
	applymovement LOCALID_DRAGON_SHRINE_CLAIR, DragonShrine_Movement_ClairJumpsBack
	waitmovement 0
	msgbox DragonShrine_Text_ClairThatCantBe
	closemessage
	applymovement LOCALID_DRAGON_SHRINE_CLAIR, DragonShrine_Movement_ClairStepsBack
	waitmovement 0
	msgbox DragonShrine_Text_ClairYoureLying
	closemessage
	applymovement LOCALID_DRAGON_SHRINE_ELDER, DragonShrine_Movement_ElderWalksToClair
	waitmovement 0
	turnobject LOCALID_DRAGON_SHRINE_CLAIR, DIR_NORTH
	textcolor NPC_TEXT_COLOR_MALE
	msgbox DragonShrine_Text_MustIInformLance
	closemessage
	applymovement LOCALID_DRAGON_SHRINE_CLAIR, Common_Movement_ExclamationMark
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox DragonShrine_Text_IUnderstand
	closemessage
	applymovement LOCALID_DRAGON_SHRINE_CLAIR, DragonShrine_Movement_ClairStepsToPlayer
	waitmovement 0
	msgbox DragonShrine_Text_HereRisingBadge
	setflag FLAG_JOHTO_BADGE08_GET
	setvar VAR_MAP_SCENE_DRAGON_SHRINE, 1
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message DragonShrine_Text_PlayerReceivedRisingBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	waitbuttonpress
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox DragonShrine_Text_RisingBadgeExplanation
	checkitem ITEM_HM07
	call_if_eq VAR_RESULT, FALSE, DragonShrine_EventScript_ClairWhereWaterfallIs
	closemessage
	applymovement LOCALID_DRAGON_SHRINE_ELDER, DragonShrine_Movement_ElderWalksAway1
	waitmovement 0
	turnobject LOCALID_DRAGON_SHRINE_CLAIR, DIR_NORTH
	applymovement LOCALID_DRAGON_SHRINE_ELDER, DragonShrine_Movement_ElderWalksAway2
	waitmovement 0
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	textcolor NPC_TEXT_COLOR_MALE
	msgbox DragonShrine_Text_ElderScoldsClair
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox DragonShrine_Text_Speechless
	closemessage
	applymovement LOCALID_DRAGON_SHRINE_CLAIR, DragonShrine_Movement_ClairWalksOut
	waitmovement 0
	playse SE_EXIT
	removeobject LOCALID_DRAGON_SHRINE_CLAIR
	waitse
	setflag FLAG_TEMP_1
	releaseall
	end

DragonShrine_EventScript_Elder1::
	lock
	faceplayer
	goto_if_set FLAG_TEMP_1, DragonShrine_EventScript_ComeAgain
	goto_if_set FLAG_TEMP_2, DragonShrine_EventScript_SymbolicDragon
	goto_if_unset FLAG_GOT_DRATINI_FROM_ELDER, DragonShrine_EventScript_GiveDratini
	msgbox DragonShrine_Text_ClairsGrandfather
	release
	end

DragonShrine_EventScript_ComeAgain::
	msgbox DragonShrine_Text_ComeAgain
	release
	end

DragonShrine_EventScript_GiveDratini::
	msgbox DragonShrine_Text_TakeThisDratini
	getpartysize
	goto_if_eq VAR_RESULT, PARTY_SIZE, DragonShrine_EventScript_PartyFull
	givemon SPECIES_DRATINI, 30
	@ Crystal's special GiveDratini: answered right every time, its 4th move is EXTREMESPEED.
	@ A party index above PARTY_SIZE means the last POKéMON in the party (the DRATINI just given).
	call_if_unset FLAG_ANSWERED_DRAGON_QUIZ_WRONG, DragonShrine_EventScript_TeachExtremeSpeed
	setflag FLAG_GOT_DRATINI_FROM_ELDER
	setflag FLAG_TEMP_2
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message DragonShrine_Text_PlayerReceivedDratini
	waitmessage
	waitfanfare
	waitbuttonpress
	textcolor NPC_TEXT_COLOR_MALE
DragonShrine_EventScript_SymbolicDragon::
	msgbox DragonShrine_Text_SymbolicDragon
	release
	end

DragonShrine_EventScript_TeachExtremeSpeed::
	setmonmove PARTY_SIZE + 1, 3, MOVE_EXTREME_SPEED
	return

DragonShrine_EventScript_PartyFull::
	msgbox DragonShrine_Text_PartyFull
	release
	end

DragonShrine_EventScript_Elder2::
	msgbox DragonShrine_Text_Elder2, MSGBOX_NPC
	end

DragonShrine_EventScript_Elder3::
	msgbox DragonShrine_Text_Elder3, MSGBOX_NPC
	end

DragonShrine_Movement_PlayerWalksIn::
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_right
	walk_slow_up
	walk_slow_up
	walk_slow_up
	step_end

DragonShrine_Movement_StepDown::
	walk_slow_down
	step_end

DragonShrine_Movement_ClairWalksIn::
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	step_end

DragonShrine_Movement_ClairJumpsBack::
	lock_facing_direction
	walk_fast_left
	step_end

DragonShrine_Movement_ClairStepsBack::
	walk_slow_left
	unlock_facing_direction
	step_end

DragonShrine_Movement_ElderWalksToClair::
	walk_slow_left
	walk_slow_left
	walk_slow_left
	face_down
	step_end

DragonShrine_Movement_ClairStepsToPlayer::
	walk_slow_right
	walk_slow_right
	step_end

DragonShrine_Movement_ElderWalksAway1::
	walk_slow_right
	walk_slow_right
	step_end

DragonShrine_Movement_ElderWalksAway2::
	walk_slow_right
	face_down
	step_end

DragonShrine_Movement_ClairWalksOut::
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

@ Only for a player who walked past HM07 in the ICE PATH: the way to the League needs it, and nobody else says where it is.
DragonShrine_EventScript_ClairWhereWaterfallIs::
	msgbox DragonShrine_Text_WhereWaterfallIs
	return
