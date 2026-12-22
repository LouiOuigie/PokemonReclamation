EcruteakCity_TinTowerEntrance_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, EcruteakCity_TinTowerEntrance_OnTransition
	.byte 0

@ The two sages at the stairs turn everyone back (with the FOGBADGE they say they await the CLEAR
@ BELL), until the player carries the CLEAR BELL (the Radio Tower's DIRECTOR gives it): then the
@ right-hand sage has stepped aside and the way to the Wise Trio is open, as in Crystal.
EcruteakCity_TinTowerEntrance_OnTransition::
	setflag FLAG_TEMP_2
	checkitem ITEM_CLEAR_BELL
	goto_if_eq VAR_RESULT, TRUE, EcruteakCity_TinTowerEntrance_EventScript_LetThrough
	goto_if_set FLAG_FOUGHT_SUICUNE, EcruteakCity_TinTowerEntrance_EventScript_LetThrough
	clearflag FLAG_TEMP_2
	end

EcruteakCity_TinTowerEntrance_EventScript_LetThrough::
	setvar VAR_TEMP_1, 1
	end

EcruteakCity_TinTowerEntrance_EventScript_SageBlocks::
	lockall
	call EcruteakCity_TinTowerEntrance_EventScript_SageSpeech
	closemessage
	applymovement OBJ_EVENT_ID_PLAYER, EcruteakCity_TinTowerEntrance_Movement_StepBack
	waitmovement 0
	releaseall
	end

EcruteakCity_TinTowerEntrance_EventScript_Sage::
	lock
	faceplayer
	call EcruteakCity_TinTowerEntrance_EventScript_SageSpeech
	release
	end

EcruteakCity_TinTowerEntrance_EventScript_SageSpeech::
	goto_if_set FLAG_FOUGHT_SUICUNE, EcruteakCity_TinTowerEntrance_EventScript_SageGoOn
	checkitem ITEM_CLEAR_BELL
	goto_if_eq VAR_RESULT, TRUE, EcruteakCity_TinTowerEntrance_EventScript_SageHearsBell
	goto_if_set FLAG_JOHTO_BADGE04_GET, EcruteakCity_TinTowerEntrance_EventScript_SageNoClearBell
	msgbox EcruteakCity_TinTowerEntrance_Text_Sage
	return

EcruteakCity_TinTowerEntrance_EventScript_SageNoClearBell::
	msgbox EcruteakCity_TinTowerEntrance_Text_Sage_NoClearBell
	return

EcruteakCity_TinTowerEntrance_EventScript_SageHearsBell::
	goto_if_set FLAG_TEMP_3, EcruteakCity_TinTowerEntrance_EventScript_SageHeardBell
	setflag FLAG_TEMP_3
	msgbox EcruteakCity_TinTowerEntrance_Text_Sage_HearsClearBell
	return

EcruteakCity_TinTowerEntrance_EventScript_SageHeardBell::
	msgbox EcruteakCity_TinTowerEntrance_Text_Sage_HeardClearBell
	return

EcruteakCity_TinTowerEntrance_EventScript_SageGoOn::
	msgbox EcruteakCity_TinTowerEntrance_Text_Sage_PleaseDoGoOn
	return

EcruteakCity_TinTowerEntrance_EventScript_WanderingSage::
	msgbox EcruteakCity_TinTowerEntrance_Text_WanderingSage, MSGBOX_NPC
	end

EcruteakCity_TinTowerEntrance_EventScript_Gramps::
	msgbox EcruteakCity_TinTowerEntrance_Text_Gramps, MSGBOX_NPC
	end

EcruteakCity_TinTowerEntrance_Movement_StepBack::
	walk_down
	step_end
