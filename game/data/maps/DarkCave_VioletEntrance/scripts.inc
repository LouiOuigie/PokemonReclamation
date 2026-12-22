DarkCave_VioletEntrance_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, DarkCave_VioletEntrance_OnTransition
	.byte 0

@ LEAF is here once she has been beaten in MT. MOON, until she is beaten here.
DarkCave_VioletEntrance_OnTransition::
	call_if_not_defeated TRAINER_LEAF_MT_MOON, DarkCave_VioletEntrance_EventScript_HideLeaf
	call_if_defeated TRAINER_LEAF_DARK_CAVE, DarkCave_VioletEntrance_EventScript_HideLeaf
	end

DarkCave_VioletEntrance_EventScript_HideLeaf::
	setflag FLAG_TEMP_5
	return

@ Pokémon Reclamation: LEAF's second battle (the project owner, 2026-12-22), stronger, as freely taken or left.
DarkCave_VioletEntrance_EventScript_Leaf::
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox DarkCave_VioletEntrance_Text_LeafChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, DarkCave_VioletEntrance_EventScript_LeafDeclined
	msgbox DarkCave_VioletEntrance_Text_LeafAccepted
	trainerbattle_no_intro TRAINER_LEAF_DARK_CAVE, DarkCave_VioletEntrance_Text_LeafDefeat
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox DarkCave_VioletEntrance_Text_LeafAfter
	checkitemspace ITEM_NUGGET
	call_if_eq VAR_RESULT, TRUE, DarkCave_VioletEntrance_EventScript_LeafGift
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox DarkCave_VioletEntrance_Text_LeafGoodbye
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_DARK_CAVE_LEAF
	fadescreen FADE_FROM_BLACK
	release
	end

DarkCave_VioletEntrance_EventScript_LeafGift::
	giveitem ITEM_NUGGET
	return

DarkCave_VioletEntrance_EventScript_LeafDeclined::
	msgbox DarkCave_VioletEntrance_Text_LeafDeclined
	release
	end
