MtMoon_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MtMoon_1F_OnTransition
	.byte 0

MtMoon_1F_OnTransition::
	setworldmapflag FLAG_WORLD_MAP_MT_MOON_1F
	call_if_lt VAR_MASTERS_LEAGUE, 2, MtMoon_1F_EventScript_HideLeaf
	call_if_defeated TRAINER_LEAF_MT_MOON, MtMoon_1F_EventScript_HideLeaf
	end

MtMoon_1F_EventScript_HideLeaf::
	setflag FLAG_TEMP_5
	return

@ Pokémon Reclamation: LEAF's first battle, where Crystal has the rival's (the project owner, 2026-12-22). She is
@ here from the summit on, hunting MOON STONES by the ladder that leads on through the cave; the player may
@ take the battle or leave it. Beaten, she hands one over and goes on to VICTORY ROAD.
MtMoon_1F_EventScript_Leaf::
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox MtMoon_1F_Text_LeafChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtMoon_1F_EventScript_LeafDeclined
	msgbox MtMoon_1F_Text_LeafAccepted
	trainerbattle_no_intro TRAINER_LEAF_MT_MOON, MtMoon_1F_Text_LeafDefeat
	lock
	faceplayer @ again: the battle let her go, and she would look around while talking
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox MtMoon_1F_Text_LeafAfter
	checkitemspace ITEM_MOON_STONE
	call_if_eq VAR_RESULT, TRUE, MtMoon_1F_EventScript_LeafGift
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox MtMoon_1F_Text_LeafGoodbye
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_MT_MOON_LEAF
	fadescreen FADE_FROM_BLACK
	release
	end

MtMoon_1F_EventScript_LeafGift::
	giveitem ITEM_MOON_STONE
	return

MtMoon_1F_EventScript_LeafDeclined::
	msgbox MtMoon_1F_Text_LeafDeclined
	release
	end

MtMoon_1F_EventScript_ZubatSign::
	msgbox MtMoon_1F_Text_ZubatIsABloodsucker, MSGBOX_SIGN
	end

MtMoon_1F_EventScript_Marcos::
	trainerbattle_single TRAINER_HIKER_MARCOS, MtMoon_1F_Text_MarcosIntro, MtMoon_1F_Text_MarcosDefeat
	msgbox MtMoon_1F_Text_MarcosPostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_1F_EventScript_Josh::
	trainerbattle_single TRAINER_YOUNGSTER_JOSH, MtMoon_1F_Text_JoshIntro, MtMoon_1F_Text_JoshDefeat
	msgbox MtMoon_1F_Text_JoshPostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_1F_EventScript_Miriam::
	trainerbattle_single TRAINER_LASS_MIRIAM, MtMoon_1F_Text_MiriamIntro, MtMoon_1F_Text_MiriamDefeat
	msgbox MtMoon_1F_Text_MiriamPostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_1F_EventScript_Iris::
	trainerbattle_single TRAINER_LASS_IRIS, MtMoon_1F_Text_IrisIntro, MtMoon_1F_Text_IrisDefeat
	msgbox MtMoon_1F_Text_IrisPostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_1F_EventScript_Jovan::
	trainerbattle_single TRAINER_SUPER_NERD_JOVAN, MtMoon_1F_Text_JovanIntro, MtMoon_1F_Text_JovanDefeat
	msgbox MtMoon_1F_Text_JovanPostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_1F_EventScript_Kent::
	trainerbattle_single TRAINER_BUG_CATCHER_KENT, MtMoon_1F_Text_KentIntro, MtMoon_1F_Text_KentDefeat
	msgbox MtMoon_1F_Text_KentPostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_1F_EventScript_Robby::
	trainerbattle_single TRAINER_BUG_CATCHER_ROBBY, MtMoon_1F_Text_RobbyIntro, MtMoon_1F_Text_RobbyDefeat
	msgbox MtMoon_1F_Text_RobbyPostBattle, MSGBOX_AUTOCLOSE
	end
