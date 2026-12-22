EcruteakCity_WiseTriosRoom_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, EcruteakCity_WiseTriosRoom_OnTransition
	.byte 0

@ The WISE TRIO guard the way to TIN TOWER. Without the CLEAR BELL three sages talk and one blocks
@ the way out (FLAG_TEMP_1 hides them); with it the trio battle (FLAG_TEMP_2 hides them) and KOJI,
@ beaten, lets the player through (Crystal's). After Suicune they have gone to the tower.
EcruteakCity_WiseTriosRoom_OnTransition::
	setflag FLAG_TEMP_1
	setflag FLAG_TEMP_2
	goto_if_set FLAG_FOUGHT_SUICUNE, EcruteakCity_WiseTriosRoom_EventScript_Open
	goto_if_set FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER, EcruteakCity_WiseTriosRoom_EventScript_Trio
	checkitem ITEM_CLEAR_BELL
	goto_if_eq VAR_RESULT, TRUE, EcruteakCity_WiseTriosRoom_EventScript_TrioBlocks
	clearflag FLAG_TEMP_1
	end

EcruteakCity_WiseTriosRoom_EventScript_TrioBlocks::
	clearflag FLAG_TEMP_2
	end

EcruteakCity_WiseTriosRoom_EventScript_Trio::
	clearflag FLAG_TEMP_2
	setobjectxyperm LOCALID_WISE_TRIO_KOJI, 6, 3
	setobjectmovementtype LOCALID_WISE_TRIO_KOJI, MOVEMENT_TYPE_FACE_DOWN
EcruteakCity_WiseTriosRoom_EventScript_Open::
	setvar VAR_TEMP_1, 1
	end

EcruteakCity_WiseTriosRoom_EventScript_CannotEnter::
	lockall
	checkitem ITEM_CLEAR_BELL
	goto_if_eq VAR_RESULT, TRUE, EcruteakCity_WiseTriosRoom_EventScript_TrioStops
	msgbox EcruteakCity_WiseTriosRoom_Text_Sage3BlocksExit
	goto EcruteakCity_WiseTriosRoom_EventScript_StepBack

EcruteakCity_WiseTriosRoom_EventScript_TrioStops::
	msgbox EcruteakCity_WiseTriosRoom_Text_TrioStops
EcruteakCity_WiseTriosRoom_EventScript_StepBack::
	closemessage
	applymovement OBJ_EVENT_ID_PLAYER, EcruteakCity_WiseTriosRoom_Movement_StepBack
	waitmovement 0
	releaseall
	end

EcruteakCity_WiseTriosRoom_EventScript_Sage1::
	msgbox EcruteakCity_WiseTriosRoom_Text_Sage1, MSGBOX_NPC
	end

EcruteakCity_WiseTriosRoom_EventScript_Sage2::
	msgbox EcruteakCity_WiseTriosRoom_Text_Sage2, MSGBOX_NPC
	end

EcruteakCity_WiseTriosRoom_EventScript_Sage3::
	msgbox EcruteakCity_WiseTriosRoom_Text_Sage3, MSGBOX_NPC
	end

EcruteakCity_WiseTriosRoom_EventScript_Gaku::
	trainerbattle_single TRAINER_SAGE_GAKU, EcruteakCity_WiseTriosRoom_Text_SageGakuSeen, EcruteakCity_WiseTriosRoom_Text_SageGakuBeaten
	msgbox EcruteakCity_WiseTriosRoom_Text_SageGakuAfterBattle, MSGBOX_AUTOCLOSE
	end

EcruteakCity_WiseTriosRoom_EventScript_Masa::
	trainerbattle_single TRAINER_SAGE_MASA, EcruteakCity_WiseTriosRoom_Text_SageMasaSeen, EcruteakCity_WiseTriosRoom_Text_SageMasaBeaten
	msgbox EcruteakCity_WiseTriosRoom_Text_SageMasaAfterBattle, MSGBOX_AUTOCLOSE
	end

@ KOJI, beaten, asks whether the player is the one the legendary POKeMON await, steps aside and
@ lets them through.
EcruteakCity_WiseTriosRoom_EventScript_Koji::
	trainerbattle_single TRAINER_SAGE_KOJI, EcruteakCity_WiseTriosRoom_Text_SageKojiSeen, EcruteakCity_WiseTriosRoom_Text_SageKojiBeaten, EcruteakCity_WiseTriosRoom_EventScript_KojiBeaten
	msgbox EcruteakCity_WiseTriosRoom_Text_SageKojiAfterBattleFinal, MSGBOX_AUTOCLOSE
	end

EcruteakCity_WiseTriosRoom_EventScript_KojiBeaten::
	goto_if_set FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER, EcruteakCity_WiseTriosRoom_EventScript_KojiFinal
	playse SE_PIN
	applymovement LOCALID_WISE_TRIO_KOJI, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox EcruteakCity_WiseTriosRoom_Text_SageKojiAfterBattleQuestion
	msgbox EcruteakCity_WiseTriosRoom_Text_SageKojiAfterBattleSpeech
	closemessage
	applymovement LOCALID_WISE_TRIO_KOJI, EcruteakCity_WiseTriosRoom_Movement_KojiStepsAside
	waitmovement 0
	setflag FLAG_KOJI_ALLOWS_PASSAGE_TO_TIN_TOWER
	setvar VAR_TEMP_1, 1
	release
	end

EcruteakCity_WiseTriosRoom_EventScript_KojiFinal::
	msgbox EcruteakCity_WiseTriosRoom_Text_SageKojiAfterBattleFinal, MSGBOX_AUTOCLOSE
	end

EcruteakCity_WiseTriosRoom_Movement_StepBack::
	walk_left
	step_end

EcruteakCity_WiseTriosRoom_Movement_KojiStepsAside::
	walk_up
	face_down
	step_end
