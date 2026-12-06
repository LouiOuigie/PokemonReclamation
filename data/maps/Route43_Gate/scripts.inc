Route43_Gate_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Route43_Gate_OnFrame
	.byte 0

@ VAR_TEMP_1 starts at 0 each time the gate is entered: one toll per visit.
Route43_Gate_OnFrame::
	map_script_2 VAR_TEMP_1, 0, Route43_Gate_EventScript_Toll
	.2byte 0

Route43_Gate_EventScript_Rocket::
	msgbox Route43_Gate_Text_MakingABundle, MSGBOX_NPC
	end

Route43_Gate_EventScript_Toll::
	setvar VAR_TEMP_1, 1
	goto_if_set FLAG_HIDE_ROUTE43_GATE_ROCKETS, Route43_Gate_EventScript_End
	lockall
	playbgm MUS_ENCOUNTER_ROCKET, 0
	playse SE_PIN
	applymovement LOCALID_ROUTE43_GATE_ROCKET1, Common_Movement_ExclamationMark
	applymovement LOCALID_ROUTE43_GATE_ROCKET2, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox Route43_Gate_Text_TollFee
	showmoneybox 0, 0
	checkmoney 1000
	removemoney 1000
	updatemoneybox
	playse SE_SHOP
	goto_if_eq VAR_RESULT, FALSE, Route43_Gate_EventScript_Broke
	msgbox Route43_Gate_Text_ThankYou
	goto Route43_Gate_EventScript_Paid

Route43_Gate_EventScript_Broke::
	msgbox Route43_Gate_Text_AllYouGot
Route43_Gate_EventScript_Paid::
	hidemoneybox
	fadedefaultbgm
	releaseall
Route43_Gate_EventScript_End::
	end
