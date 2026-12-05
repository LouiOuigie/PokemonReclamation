EcruteakCity_TinTowerEntrance_MapScripts::
	.byte 0

@ TIN TOWER is not built yet: the two sages at the stairs turn everyone back. With the FOGBADGE
@ they give Crystal's after-the-beasts reason (they await the CLEAR BELL).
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
	goto_if_set FLAG_JOHTO_BADGE04_GET, EcruteakCity_TinTowerEntrance_EventScript_SageNoClearBell
	msgbox EcruteakCity_TinTowerEntrance_Text_Sage
	return

EcruteakCity_TinTowerEntrance_EventScript_SageNoClearBell::
	msgbox EcruteakCity_TinTowerEntrance_Text_Sage_NoClearBell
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
