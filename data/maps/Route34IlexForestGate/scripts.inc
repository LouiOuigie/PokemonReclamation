Route34IlexForestGate_MapScripts::
	.byte 0

@ Crystal's teacher gives TM12 Sweet Scent. Gen 3's TM12 is Taunt; as with
@ other Crystal TMs, the TM of the same number is given instead.
@ (Her Celebi-event lines and the Lass's second spot come with the post-game.)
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

@ Route 34 is not built yet. The guard stands in the north doorway until it
@ is; remove him (FLAG_HIDE_ROUTE34_ILEX_FOREST_GATE_GUARD) then.
Route34IlexForestGate_EventScript_Guard::
	msgbox Route34IlexForestGate_Text_Guard, MSGBOX_NPC
	end
