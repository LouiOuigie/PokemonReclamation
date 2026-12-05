EcruteakCity_WiseTriosRoom_MapScripts::
	.byte 0

@ The WISE TRIO guard the way to TIN TOWER (not built yet). Crystal's trio battles come with the
@ CLEAR BELL; for now they only talk.
EcruteakCity_WiseTriosRoom_EventScript_CannotEnter::
	lockall
	msgbox EcruteakCity_WiseTriosRoom_Text_Sage3BlocksExit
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
	msgbox EcruteakCity_WiseTriosRoom_Text_SageGakuAfterBattle, MSGBOX_NPC
	end

EcruteakCity_WiseTriosRoom_EventScript_Masa::
	msgbox EcruteakCity_WiseTriosRoom_Text_SageMasaAfterBattle, MSGBOX_NPC
	end

EcruteakCity_WiseTriosRoom_EventScript_Koji::
	msgbox EcruteakCity_WiseTriosRoom_Text_Sage3, MSGBOX_NPC
	end

EcruteakCity_WiseTriosRoom_Movement_StepBack::
	walk_left
	step_end
