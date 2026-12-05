Route35_NationalParkGate_MapScripts::
	.byte 0

@ The NATIONAL PARK is not built yet; remove the officer's block, his trigger and add the
@ north warps when it is.
Route35_NationalParkGate_EventScript_Officer::
	msgbox Route35_NationalParkGate_Text_Closed, MSGBOX_NPC
	end

Route35_NationalParkGate_EventScript_OfficerStop::
	lockall
	applymovement LOCALID_ROUTE35_PARK_GATE_OFFICER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	msgbox Route35_NationalParkGate_Text_Closed
	closemessage
	applymovement LOCALID_ROUTE35_PARK_GATE_OFFICER, Common_Movement_WalkInPlaceFasterDown
	applymovement OBJ_EVENT_ID_PLAYER, Route34_Movement_StepBack
	waitmovement 0
	releaseall
	end

Route35_NationalParkGate_EventScript_Youngster::
	msgbox Route35_NationalParkGate_Text_Youngster, MSGBOX_NPC
	end
