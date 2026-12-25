GoldenrodCity_Gym_MapScripts::
	.byte 0

@ ---- Whitney ----
@ As in Crystal: she cries after losing and only hands over the PLAINBADGE once
@ Bridget has walked over (the trigger by her platform) and she has calmed down.
GoldenrodCity_Gym_EventScript_Whitney::
	trainerbattle_single TRAINER_LEADER_WHITNEY, GoldenrodCity_Gym_Text_WhitneyIntro, GoldenrodCity_Gym_Text_WhitneyDefeat, GoldenrodCity_Gym_EventScript_DefeatedWhitney, NO_MUSIC
	goto_if_eq VAR_MAP_SCENE_GOLDENROD_GYM, 1, GoldenrodCity_Gym_EventScript_WhitneyStillCrying
	goto_if_unset FLAG_JOHTO_BADGE03_GET, GoldenrodCity_Gym_EventScript_GivePlainBadge
	goto_if_unset FLAG_GOT_TM45_FROM_WHITNEY, GoldenrodCity_Gym_EventScript_GiveAttract
	goto_if_ge VAR_MASTERS_LEAGUE, 2, GoldenrodCity_Gym_EventScript_WhitneyMasters
	msgbox GoldenrodCity_Gym_Text_WhitneyGoodCry
	release
	end

GoldenrodCity_Gym_EventScript_DefeatedWhitney::
	setvar VAR_MAP_SCENE_GOLDENROD_GYM, 1
	settrainerflag TRAINER_LASS_CARRIE
	settrainerflag TRAINER_LASS_BRIDGET
	settrainerflag TRAINER_BEAUTY_VICTORIA
	settrainerflag TRAINER_BEAUTY_SAMANTHA
GoldenrodCity_Gym_EventScript_WhitneyStillCrying::
	msgbox GoldenrodCity_Gym_Text_WhitneyYouMeanie
	release
	end

GoldenrodCity_Gym_EventScript_GivePlainBadge::
	msgbox GoldenrodCity_Gym_Text_WhitneyWhatDoYouWant
	setflag FLAG_JOHTO_BADGE03_GET
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message GoldenrodCity_Gym_Text_ReceivedPlainBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox GoldenrodCity_Gym_Text_WhitneyExplainBadge
GoldenrodCity_Gym_EventScript_GiveAttract::
	checkitemspace ITEM_TM45
	goto_if_eq VAR_RESULT, FALSE, GoldenrodCity_Gym_EventScript_NoRoomForAttract
	giveitem_msg GoldenrodCity_Gym_Text_ReceivedTM45, ITEM_TM45
	setflag FLAG_GOT_TM45_FROM_WHITNEY
	msgbox GoldenrodCity_Gym_Text_WhitneyExplainAttract
	release
	end

GoldenrodCity_Gym_EventScript_NoRoomForAttract::
	msgbox GoldenrodCity_Gym_Text_WhitneyNoRoom
	release
	end

@ Walking away from the crying Whitney: Bridget comes over and explains.
GoldenrodCity_Gym_EventScript_WhitneyCries::
	lockall
	playse SE_PIN
	applymovement LOCALID_GOLDENROD_GYM_BRIDGET, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_GOLDENROD_GYM_BRIDGET, GoldenrodCity_Gym_Movement_BridgetWalksUp
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox GoldenrodCity_Gym_Text_BridgetWhitneyCries
	closemessage
	applymovement LOCALID_GOLDENROD_GYM_BRIDGET, GoldenrodCity_Gym_Movement_BridgetWalksAway
	waitmovement 0
	setvar VAR_MAP_SCENE_GOLDENROD_GYM, 2
	releaseall
	end

GoldenrodCity_Gym_Movement_BridgetWalksUp::
	walk_left
	face_up
	step_end

GoldenrodCity_Gym_Movement_BridgetWalksAway::
	walk_right
	face_left
	step_end

@ ---- Trainers (Crystal's teams, levels +4 like Whitney: docs/adr/0004) ----

GoldenrodCity_Gym_EventScript_Carrie::
	trainerbattle_single TRAINER_LASS_CARRIE, GoldenrodCity_Gym_Text_CarrieIntro, GoldenrodCity_Gym_Text_CarrieDefeat
	msgbox GoldenrodCity_Gym_Text_CarriePostBattle, MSGBOX_AUTOCLOSE
	end

GoldenrodCity_Gym_EventScript_Bridget::
	trainerbattle_single TRAINER_LASS_BRIDGET, GoldenrodCity_Gym_Text_BridgetIntro, GoldenrodCity_Gym_Text_BridgetDefeat
	msgbox GoldenrodCity_Gym_Text_BridgetPostBattle, MSGBOX_AUTOCLOSE
	end

GoldenrodCity_Gym_EventScript_Victoria::
	trainerbattle_single TRAINER_BEAUTY_VICTORIA, GoldenrodCity_Gym_Text_VictoriaIntro, GoldenrodCity_Gym_Text_VictoriaDefeat
	msgbox GoldenrodCity_Gym_Text_VictoriaPostBattle, MSGBOX_AUTOCLOSE
	end

GoldenrodCity_Gym_EventScript_Samantha::
	trainerbattle_single TRAINER_BEAUTY_SAMANTHA, GoldenrodCity_Gym_Text_SamanthaIntro, GoldenrodCity_Gym_Text_SamanthaDefeat
	msgbox GoldenrodCity_Gym_Text_SamanthaPostBattle, MSGBOX_AUTOCLOSE
	end

GoldenrodCity_Gym_EventScript_GymGuy::
	goto_if_defeated TRAINER_LEADER_WHITNEY, GoldenrodCity_Gym_EventScript_GymGuyWon
	msgbox GoldenrodCity_Gym_Text_GymGuyAdvice, MSGBOX_NPC
	end

GoldenrodCity_Gym_EventScript_GymGuyWon::
	msgbox GoldenrodCity_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

GoldenrodCity_Gym_EventScript_GymStatue::
	msgbox GoldenrodCity_Gym_Text_GymStatue, MSGBOX_SIGN
	end

@ Pokémon Reclamation, the Masters League: WHITNEY's full team (the project owner's, 2026-12-24), from the summit on.
@ The player may take the battle or leave it, as often as they like.
GoldenrodCity_Gym_EventScript_WhitneyMasters::
	goto_if_defeated TRAINER_LEADER_WHITNEY_MASTERS, GoldenrodCity_Gym_EventScript_WhitneyMastersAgain
	msgbox GoldenrodCity_Gym_Text_WhitneyMastersChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, GoldenrodCity_Gym_EventScript_WhitneyMastersDeclined
	goto GoldenrodCity_Gym_EventScript_WhitneyMastersBattle

GoldenrodCity_Gym_EventScript_WhitneyMastersAgain::
	msgbox GoldenrodCity_Gym_Text_WhitneyMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, GoldenrodCity_Gym_EventScript_WhitneyMastersDeclined
GoldenrodCity_Gym_EventScript_WhitneyMastersBattle::
	msgbox GoldenrodCity_Gym_Text_WhitneyMastersAccepted
	trainerbattle_no_intro TRAINER_LEADER_WHITNEY_MASTERS, GoldenrodCity_Gym_Text_WhitneyMastersDefeat
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox GoldenrodCity_Gym_Text_WhitneyMastersAfter
	release
	end

GoldenrodCity_Gym_EventScript_WhitneyMastersDeclined::
	msgbox GoldenrodCity_Gym_Text_WhitneyMastersDeclined
	release
	end
