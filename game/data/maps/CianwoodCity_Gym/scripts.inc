CianwoodCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, CianwoodCity_Gym_OnTransition
	.byte 0

@ From the summit on, when CHUCK battles again, his three boulders are gone: no STRENGTH needed (the project owner,
@ 2026-12-27).
CianwoodCity_Gym_OnTransition::
	call_if_ge VAR_MASTERS_LEAGUE, 2, CianwoodCity_Gym_EventScript_ClearBoulders
	end

CianwoodCity_Gym_EventScript_ClearBoulders::
	setflag FLAG_TEMP_12
	return

CianwoodCity_Gym_EventScript_Statue::
	goto_if_set FLAG_JOHTO_BADGE05_GET, CianwoodCity_Gym_EventScript_StatueWon
	msgbox CianwoodCity_Gym_Text_Statue, MSGBOX_SIGN
	end

CianwoodCity_Gym_EventScript_StatueWon::
	msgbox CianwoodCity_Gym_Text_StatueWon, MSGBOX_SIGN
	end

CianwoodCity_Gym_EventScript_Yoshi::
	trainerbattle_single TRAINER_BLACK_BELT_YOSHI, CianwoodCity_Gym_Text_YoshiSeen, CianwoodCity_Gym_Text_YoshiBeaten
	msgbox CianwoodCity_Gym_Text_YoshiAfter, MSGBOX_AUTOCLOSE
	end

CianwoodCity_Gym_EventScript_Lao::
	trainerbattle_single TRAINER_BLACK_BELT_LAO, CianwoodCity_Gym_Text_LaoSeen, CianwoodCity_Gym_Text_LaoBeaten
	msgbox CianwoodCity_Gym_Text_LaoAfter, MSGBOX_AUTOCLOSE
	end

CianwoodCity_Gym_EventScript_Nob::
	trainerbattle_single TRAINER_BLACK_BELT_NOB, CianwoodCity_Gym_Text_NobSeen, CianwoodCity_Gym_Text_NobBeaten
	msgbox CianwoodCity_Gym_Text_NobAfter, MSGBOX_AUTOCLOSE
	end

CianwoodCity_Gym_EventScript_Lung::
	trainerbattle_single TRAINER_BLACK_BELT_LUNG, CianwoodCity_Gym_Text_LungSeen, CianwoodCity_Gym_Text_LungBeaten
	msgbox CianwoodCity_Gym_Text_LungAfter, MSGBOX_AUTOCLOSE
	end

@ ---- Chuck (PRIMEAPE 37, HITMONTOP 38, MACHOKE 38, POLIWRATH 40: the project owner's team,
@ docs/adr/0004). STORMBADGE and TM01 FOCUS PUNCH (Crystal's TM01 is DYNAMICPUNCH). ----
CianwoodCity_Gym_EventScript_Chuck::
	lock
	faceplayer
	goto_if_set FLAG_JOHTO_BADGE05_GET, CianwoodCity_Gym_EventScript_ChuckDone
	msgbox CianwoodCity_Gym_Text_Intro1
	closemessage
	applymovement LOCALID_CIANWOOD_GYM_CHUCK, Common_Movement_FaceRight
	waitmovement 0
	msgbox CianwoodCity_Gym_Text_Intro2
	closemessage
	applymovement LOCALID_CIANWOOD_GYM_BOULDER, CianwoodCity_Gym_Movement_ChuckThrowsBoulder
	waitmovement 0
	playse SE_M_STRENGTH
	removeobject LOCALID_CIANWOOD_GYM_BOULDER
	setflag FLAG_HIDE_CIANWOOD_GYM_BOULDER
	waitse
	delay 30
	applymovement LOCALID_CIANWOOD_GYM_CHUCK, Common_Movement_FacePlayer
	waitmovement 0
	trainerbattle_single TRAINER_LEADER_CHUCK, CianwoodCity_Gym_Text_Intro3, CianwoodCity_Gym_Text_Loss, CianwoodCity_Gym_EventScript_ChuckDefeated, NO_MUSIC
	goto CianwoodCity_Gym_EventScript_ChuckDone

CianwoodCity_Gym_EventScript_ChuckDefeated::
	setflag FLAG_JOHTO_BADGE05_GET
	settrainerflag TRAINER_BLACK_BELT_YOSHI
	settrainerflag TRAINER_BLACK_BELT_LAO
	settrainerflag TRAINER_BLACK_BELT_NOB
	settrainerflag TRAINER_BLACK_BELT_LUNG
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message CianwoodCity_Gym_Text_GetBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	textcolor NPC_TEXT_COLOR_MALE
	msgbox CianwoodCity_Gym_Text_ExplainBadge
CianwoodCity_Gym_EventScript_ChuckGiveTM::
	checkitemspace ITEM_TM01
	goto_if_eq VAR_RESULT, FALSE, CianwoodCity_Gym_EventScript_ChuckNoRoom
	giveitem_msg CianwoodCity_Gym_Text_ReceivedTM, ITEM_TM01
	setflag FLAG_GOT_TM01_FROM_CHUCK
	msgbox CianwoodCity_Gym_Text_ExplainTM
	release
	end

CianwoodCity_Gym_EventScript_ChuckDone::
	goto_if_unset FLAG_GOT_TM01_FROM_CHUCK, CianwoodCity_Gym_EventScript_ChuckGiveTM
	goto_if_ge VAR_MASTERS_LEAGUE, 2, CianwoodCity_Gym_EventScript_ChuckMasters
	msgbox CianwoodCity_Gym_Text_After
	release
	end

CianwoodCity_Gym_EventScript_ChuckNoRoom::
	msgbox CianwoodCity_Gym_Text_NoRoom
	release
	end

CianwoodCity_Gym_Movement_ChuckThrowsBoulder::
	jump_in_place_up
	jump_2_right
	step_end

@ Pokémon Reclamation, the Masters League: CHUCK's full team (the project owner's, 2026-12-24), from the summit on.
@ The player may take the battle or leave it, as often as they like.
CianwoodCity_Gym_EventScript_ChuckMasters::
	goto_if_defeated TRAINER_LEADER_CHUCK_MASTERS, CianwoodCity_Gym_EventScript_ChuckMastersAgain
	msgbox CianwoodCity_Gym_Text_ChuckMastersChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CianwoodCity_Gym_EventScript_ChuckMastersDeclined
	goto CianwoodCity_Gym_EventScript_ChuckMastersBattle

CianwoodCity_Gym_EventScript_ChuckMastersAgain::
	msgbox CianwoodCity_Gym_Text_ChuckMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CianwoodCity_Gym_EventScript_ChuckMastersDeclined
CianwoodCity_Gym_EventScript_ChuckMastersBattle::
	msgbox CianwoodCity_Gym_Text_ChuckMastersAccepted
	trainerbattle_no_intro TRAINER_LEADER_CHUCK_MASTERS, CianwoodCity_Gym_Text_ChuckMastersDefeat
	textcolor NPC_TEXT_COLOR_MALE
	msgbox CianwoodCity_Gym_Text_ChuckMastersAfter
	release
	end

CianwoodCity_Gym_EventScript_ChuckMastersDeclined::
	msgbox CianwoodCity_Gym_Text_ChuckMastersDeclined
	release
	end
