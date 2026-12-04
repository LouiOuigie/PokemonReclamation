Route35_GoldenrodGate_MapScripts::
	.byte 0

@ Route 35 is not built yet; remove the officer, his trigger and add the north warps when it is.
Route35_GoldenrodGate_EventScript_Officer::
	msgbox Route35_GoldenrodGate_Text_Closed, MSGBOX_NPC
	end

Route35_GoldenrodGate_EventScript_OfficerStop::
	lockall
	applymovement LOCALID_ROUTE35_GATE_OFFICER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	msgbox Route35_GoldenrodGate_Text_Closed
	closemessage
	applymovement LOCALID_ROUTE35_GATE_OFFICER, Common_Movement_WalkInPlaceFasterDown
	applymovement OBJ_EVENT_ID_PLAYER, Route34_Movement_StepBack
	waitmovement 0
	releaseall
	end

Route35_GoldenrodGate_EventScript_PokefanF::
	msgbox Route35_GoldenrodGate_Text_PokefanF, MSGBOX_NPC
	end
