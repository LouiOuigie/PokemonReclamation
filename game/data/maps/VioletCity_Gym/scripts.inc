VioletCity_Gym_MapScripts::
	.byte 0

VioletCity_Gym_EventScript_Falkner::
	trainerbattle_single TRAINER_LEADER_FALKNER, VioletCity_Gym_Text_FalknerIntro, VioletCity_Gym_Text_FalknerDefeat, VioletCity_Gym_EventScript_DefeatedFalkner, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_FALKNER, VioletCity_Gym_EventScript_GiveFalknersTM
	goto_if_ge VAR_MASTERS_LEAGUE, 2, VioletCity_Gym_EventScript_FalknerMasters
	msgbox VioletCity_Gym_Text_FalknerPostBattle
	release
	end

@ The Zephyr Badge. Winning also defeats the Gym's trainers and brings Elm's aide
@ to the Gym's door (then Gold waits near the south exit).
VioletCity_Gym_EventScript_DefeatedFalkner::
	setflag FLAG_JOHTO_BADGE01_GET
	settrainerflag TRAINER_BIRD_KEEPER_ROD
	settrainerflag TRAINER_BIRD_KEEPER_ABE
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message VioletCity_Gym_Text_ReceivedZephyrBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Gym_Text_FalknerExplainBadge
	goto_if_ge VAR_MAP_SCENE_VIOLET_CITY, 1, VioletCity_Gym_EventScript_GiveFalknersTM
	setvar VAR_MAP_SCENE_VIOLET_CITY, 1
	goto VioletCity_Gym_EventScript_GiveFalknersTM
	end

VioletCity_Gym_EventScript_GiveFalknersTM::
	msgbox VioletCity_Gym_Text_FalknerTakeThis
	checkitemspace ITEM_TM40
	goto_if_eq VAR_RESULT, FALSE, VioletCity_Gym_EventScript_NoRoomForFalknersTM
	giveitem_msg VioletCity_Gym_Text_ReceivedTM40FromFalkner, ITEM_TM40
	setflag FLAG_GOT_TM_FROM_FALKNER
	msgbox VioletCity_Gym_Text_FalknerExplainTM
	release
	end

VioletCity_Gym_EventScript_NoRoomForFalknersTM::
	msgbox VioletCity_Gym_Text_FalknerNoRoom
	release
	end

VioletCity_Gym_EventScript_GymGuy::
	msgbox VioletCity_Gym_Text_GymGuyAdvice, MSGBOX_NPC
	end

VioletCity_Gym_EventScript_GymStatue::
	msgbox VioletCity_Gym_Text_GymStatue, MSGBOX_SIGN
	end

VioletCity_Gym_EventScript_Rod::
	trainerbattle_single TRAINER_BIRD_KEEPER_ROD, VioletCity_Gym_Text_RodIntro, VioletCity_Gym_Text_RodDefeat
	msgbox VioletCity_Gym_Text_RodPostBattle, MSGBOX_AUTOCLOSE
	end

VioletCity_Gym_EventScript_Abe::
	trainerbattle_single TRAINER_BIRD_KEEPER_ABE, VioletCity_Gym_Text_AbeIntro, VioletCity_Gym_Text_AbeDefeat
	msgbox VioletCity_Gym_Text_AbePostBattle, MSGBOX_AUTOCLOSE
	end

@ Pokémon Reclamation, the Masters League: FALKNER's full team (the project owner's, 2026-12-24), from the summit on.
@ The player may take the battle or leave it, as often as they like.
VioletCity_Gym_EventScript_FalknerMasters::
	goto_if_defeated TRAINER_LEADER_FALKNER_MASTERS, VioletCity_Gym_EventScript_FalknerMastersAgain
	msgbox VioletCity_Gym_Text_FalknerMastersChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, VioletCity_Gym_EventScript_FalknerMastersDeclined
	goto VioletCity_Gym_EventScript_FalknerMastersBattle

VioletCity_Gym_EventScript_FalknerMastersAgain::
	msgbox VioletCity_Gym_Text_FalknerMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, VioletCity_Gym_EventScript_FalknerMastersDeclined
VioletCity_Gym_EventScript_FalknerMastersBattle::
	msgbox VioletCity_Gym_Text_FalknerMastersAccepted
	trainerbattle_no_intro TRAINER_LEADER_FALKNER_MASTERS, VioletCity_Gym_Text_FalknerMastersDefeat
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Gym_Text_FalknerMastersAfter
	release
	end

VioletCity_Gym_EventScript_FalknerMastersDeclined::
	msgbox VioletCity_Gym_Text_FalknerMastersDeclined
	release
	end
