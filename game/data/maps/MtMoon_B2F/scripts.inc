MtMoon_B2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MtMoon_B2F_OnTransition
	.byte 0

MtMoon_B2F_OnTransition::
	call MtMoon_B2F_EventScript_CheckSteven
	call_if_unset FLAG_GOT_FOSSIL_FROM_MT_MOON, MtMoon_B2F_EventScript_ShowFossils
	end

MtMoon_B2F_EventScript_ShowFossils::
	clearflag FLAG_HIDE_DOME_FOSSIL
	clearflag FLAG_HIDE_HELIX_FOSSIL
	return

MtMoon_B2F_EventScript_MiguelTrigger::
	lockall
	applymovement LOCALID_MIGUEL, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	call MtMoon_B2F_EventScript_BattleMiguel
	releaseall
	end

MtMoon_B2F_EventScript_Miguel::
	lock
	faceplayer
	goto_if_set FLAG_GOT_FOSSIL_FROM_MT_MOON, MtMoon_B2F_EventScript_MiguelFossilPicked
	goto_if_defeated TRAINER_SUPER_NERD_MIGUEL, MtMoon_B2F_EventScript_MiguelGoPickFossil
	call MtMoon_B2F_EventScript_BattleMiguel
	release
	end

MtMoon_B2F_EventScript_BattleMiguel::
	textcolor NPC_TEXT_COLOR_MALE
	message MtMoon_B2F_Text_MiguelIntro
	waitmessage
	playbgm MUS_ENCOUNTER_GYM_LEADER, 0
	waitbuttonpress
	setvar VAR_LAST_TALKED, LOCALID_MIGUEL
	trainerbattle_no_intro TRAINER_SUPER_NERD_MIGUEL, MtMoon_B2F_Text_MiguelDefeat
	setvar VAR_MAP_SCENE_MT_MOON_B2F, 1
	msgbox MtMoon_B2F_Text_WellEachTakeAFossil
	return

MtMoon_B2F_EventScript_MiguelFossilPicked::
	msgbox MtMoon_B2F_Text_LabOnCinnabarRegeneratesFossils
	release
	end

MtMoon_B2F_EventScript_MiguelGoPickFossil::
	msgbox MtMoon_B2F_Text_WellEachTakeAFossil
	release
	end

MtMoon_B2F_EventScript_DomeFossil::
	lock
	faceplayer
	msgbox MtMoon_B2F_Text_YouWantDomeFossil, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtMoon_B2F_EventScript_DontTakeFossil
	removeobject LOCALID_DOME_FOSSIL
	giveitem_msg MtMoon_B2F_Text_ObtainedDomeFossil, ITEM_DOME_FOSSIL, 1, MUS_OBTAIN_KEY_ITEM
	closemessage
	special QuestLog_CutRecording
	delay 10
	applymovement LOCALID_MIGUEL, MtMoon_B2F_Movement_MiguelToHelixFossil
	waitmovement 0
	copyobjectxytoperm LOCALID_MIGUEL
	textcolor NPC_TEXT_COLOR_MALE
	playfanfare MUS_OBTAIN_KEY_ITEM
	message MtMoon_B2F_Text_ThenThisFossilIsMine
	waitmessage
	waitfanfare
	removeobject LOCALID_HELIX_FOSSIL
	setflag FLAG_GOT_DOME_FOSSIL
	setflag FLAG_GOT_FOSSIL_FROM_MT_MOON
	release
	end

MtMoon_B2F_Movement_MiguelToHelixFossil::
	walk_right
	walk_up
	walk_up
	walk_up
	step_end

MtMoon_B2F_EventScript_HelixFossil::
	lock
	faceplayer
	msgbox MtMoon_B2F_Text_YouWantHelixFossil, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtMoon_B2F_EventScript_DontTakeFossil
	removeobject LOCALID_HELIX_FOSSIL
	giveitem_msg MtMoon_B2F_Text_ObtainedHelixFossil, ITEM_HELIX_FOSSIL, 1, MUS_OBTAIN_KEY_ITEM
	closemessage
	special QuestLog_CutRecording
	delay 10
	applymovement LOCALID_MIGUEL, MtMoon_B2F_Movement_MiguelToDomeFossil
	waitmovement 0
	copyobjectxytoperm LOCALID_MIGUEL
	textcolor NPC_TEXT_COLOR_MALE
	playfanfare MUS_OBTAIN_KEY_ITEM
	message MtMoon_B2F_Text_ThenThisFossilIsMine
	waitmessage
	waitfanfare
	removeobject LOCALID_DOME_FOSSIL
	setflag FLAG_GOT_HELIX_FOSSIL
	setflag FLAG_GOT_FOSSIL_FROM_MT_MOON
	release
	end

MtMoon_B2F_EventScript_DontTakeFossil::
	release
	end

MtMoon_B2F_Movement_MiguelToDomeFossil::
	walk_up
	walk_up
	walk_up
	step_end

MtMoon_B2F_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT, MtMoon_B2F_Text_Grunt1Intro, MtMoon_B2F_Text_Grunt1Defeat
	msgbox MtMoon_B2F_Text_Grunt1PostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_B2F_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_2, MtMoon_B2F_Text_Grunt2Intro, MtMoon_B2F_Text_Grunt2Defeat
	msgbox MtMoon_B2F_Text_Grunt2PostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_B2F_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_3, MtMoon_B2F_Text_Grunt3Intro, MtMoon_B2F_Text_Grunt3Defeat
	msgbox MtMoon_B2F_Text_Grunt3PostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_B2F_EventScript_Grunt4::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_4, MtMoon_B2F_Text_Grunt4Intro, MtMoon_B2F_Text_Grunt4Defeat
	msgbox MtMoon_B2F_Text_Grunt4PostBattle, MSGBOX_AUTOCLOSE
	end

@ Pokémon Reclamation, the Masters League: STEVEN, from HOENN (the project owner, 2026-12-24). The player may take the
@ battle or leave it, as often as they like.
@ STEVEN comes once HOENN's ELITE FOUR are beaten.
MtMoon_B2F_EventScript_CheckSteven::
	goto_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY_MASTERS, MtMoon_B2F_EventScript_HideSteven
	goto_if_not_defeated TRAINER_ELITE_FOUR_PHOEBE_MASTERS, MtMoon_B2F_EventScript_HideSteven
	goto_if_not_defeated TRAINER_ELITE_FOUR_GLACIA_MASTERS, MtMoon_B2F_EventScript_HideSteven
	goto_if_not_defeated TRAINER_ELITE_FOUR_DRAKE_MASTERS, MtMoon_B2F_EventScript_HideSteven
	return

MtMoon_B2F_EventScript_HideSteven::
	setflag FLAG_TEMP_5
	return

MtMoon_B2F_EventScript_Steven::
	lock
	faceplayer
	goto_if_defeated TRAINER_CHAMPION_STEVEN_MASTERS, MtMoon_B2F_EventScript_StevenAgain
	msgbox MtMoon_B2F_Text_StevenChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtMoon_B2F_EventScript_StevenDeclined
	goto MtMoon_B2F_EventScript_StevenBattle

MtMoon_B2F_EventScript_StevenAgain::
	goto_if_unset FLAG_GOT_FOSSIL_MON_FROM_STEVEN, MtMoon_B2F_EventScript_StevenPrize
	msgbox MtMoon_B2F_Text_StevenAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtMoon_B2F_EventScript_StevenNotAgain
MtMoon_B2F_EventScript_StevenBattle::
	msgbox MtMoon_B2F_Text_StevenAccepted
	trainerbattle_no_intro TRAINER_CHAMPION_STEVEN_MASTERS, MtMoon_B2F_Text_StevenDefeat
	textcolor NPC_TEXT_COLOR_MALE
	msgbox MtMoon_B2F_Text_StevenAfter
	goto_if_set FLAG_GOT_FOSSIL_MON_FROM_STEVEN, MtMoon_B2F_EventScript_StevenNotAgain
@ Once, when beaten; later, to a player who could not decide, had no room, or beat him before there was a prize.
MtMoon_B2F_EventScript_StevenPrize::
	msgbox MtMoon_B2F_Text_StevenPrize
MtMoon_B2F_EventScript_StevenChoose::
	message MtMoon_B2F_Text_StevenChoose
	waitmessage
	multichoice 18, 6, MULTICHOICE_LILEEP_ANORITH, FALSE
	setvar VAR_TEMP_1, SPECIES_LILEEP
	call_if_eq VAR_RESULT, 1, MtMoon_B2F_EventScript_StevenPickAnorith
	goto_if_eq VAR_RESULT, SCR_MENU_CANCEL, MtMoon_B2F_EventScript_StevenLater
	bufferspeciesname STR_VAR_1, VAR_TEMP_1
	showmonpic VAR_TEMP_1, 10, 3
	msgbox MtMoon_B2F_Text_StevenSure, MSGBOX_YESNO
	hidemonpic
	goto_if_eq VAR_RESULT, NO, MtMoon_B2F_EventScript_StevenChoose
	call MastersLeague_EventScript_GivePrizeMon
	goto_if_eq VAR_TEMP_2, FALSE, MtMoon_B2F_EventScript_StevenNotAgain
	setflag FLAG_GOT_FOSSIL_MON_FROM_STEVEN
	msgbox MtMoon_B2F_Text_StevenGave
MtMoon_B2F_EventScript_StevenNotAgain::
	release
	end

MtMoon_B2F_EventScript_StevenPickAnorith::
	setvar VAR_TEMP_1, SPECIES_ANORITH
	return

MtMoon_B2F_EventScript_StevenLater::
	msgbox MtMoon_B2F_Text_StevenLater
	release
	end

MtMoon_B2F_EventScript_StevenDeclined::
	msgbox MtMoon_B2F_Text_StevenDeclined
	release
	end
