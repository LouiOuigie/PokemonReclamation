Route34IlexForestGate_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Route34IlexForestGate_OnTransition
	.byte 0

@ While the forest is restless (VAR_CELEBI_SCENE 5) the teacher stands in the passage and warns
@ whoever walks down to the forest; the Lass is in the forest, by the shrine.
Route34IlexForestGate_OnTransition::
	setflag FLAG_TEMP_3
	goto_if_ne VAR_CELEBI_SCENE, 5, EventScript_Return
	setflag FLAG_TEMP_2
	clearflag FLAG_TEMP_3
	setvar VAR_TEMP_1, 1
	end

@ She warns once per visit, and lets the player by (Crystal's pulls the player back every time,
@ on one of the two ways past her).
Route34IlexForestGate_EventScript_TeacherWarns::
	specialvar VAR_RESULT, GetPlayerFacingDirection
	goto_if_eq VAR_RESULT, DIR_NORTH, EventScript_Return	@ coming out of the forest
	lockall
	setvar VAR_TEMP_1, 0
	playse SE_PIN
	applymovement LOCALID_ROUTE34_ILEX_GATE_TEACHER, Common_Movement_ExclamationMark
	waitmovement 0
	getplayerxy VAR_0x8004, VAR_0x8005
	call_if_eq VAR_0x8004, 5, Route34IlexForestGate_EventScript_TeacherStepsCloser
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox Route34IlexForestGate_Text_TeacherForestRestless
	releaseall
	end

Route34IlexForestGate_EventScript_TeacherStepsCloser::
	applymovement LOCALID_ROUTE34_ILEX_GATE_TEACHER, Route34IlexForestGate_Movement_TeacherStepsCloser
	waitmovement 0
	return

Route34IlexForestGate_EventScript_TeacherRestless::
	msgbox Route34IlexForestGate_Text_TeacherForestRestless, MSGBOX_NPC
	end

Route34IlexForestGate_Movement_TeacherStepsCloser::
	walk_right
	step_end

@ Crystal's teacher gives TM12 Sweet Scent. Gen 3's TM12 is Taunt; as with
@ other Crystal TMs, the TM of the same number is given instead.
Route34IlexForestGate_EventScript_Teacher::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM12_IN_ROUTE34_ILEX_FOREST_GATE, Route34IlexForestGate_EventScript_TeacherAfter
	msgbox Route34IlexForestGate_Text_TeacherTakeThis
	checkitemspace ITEM_TM12
	goto_if_eq VAR_RESULT, FALSE, Route34IlexForestGate_EventScript_TeacherNoRoom
	giveitem_msg Route34IlexForestGate_Text_ReceivedTM12, ITEM_TM12
	setflag FLAG_GOT_TM12_IN_ROUTE34_ILEX_FOREST_GATE
Route34IlexForestGate_EventScript_TeacherAfter::
	msgbox Route34IlexForestGate_Text_TeacherExplainTM
	release
	end

Route34IlexForestGate_EventScript_TeacherNoRoom::
	msgbox Route34IlexForestGate_Text_TeacherNoRoom
	release
	end

Route34IlexForestGate_EventScript_Butterfree::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_BUTTERFREE, CRY_MODE_NORMAL
	msgbox Route34IlexForestGate_Text_Butterfree
	waitmoncry
	release
	end

Route34IlexForestGate_EventScript_Lass::
	msgbox Route34IlexForestGate_Text_Lass, MSGBOX_NPC
	end
