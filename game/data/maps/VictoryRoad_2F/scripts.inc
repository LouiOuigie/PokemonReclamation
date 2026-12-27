VictoryRoad_2F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, VictoryRoad_2F_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, VictoryRoad_2F_OnTransition
	.byte 0

VictoryRoad_2F_OnLoad::
	call_if_ne VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER1, 100, VictoryRoad_2F_EventScript_SetRockBarrier1
	call_if_ne VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER2, 100, VictoryRoad_2F_EventScript_SetRockBarrier2
	end

VictoryRoad_2F_EventScript_SetRockBarrier1::
	setmetatile 13, 10, METATILE_Cave_RockBarrier_Top, 1
	setmetatile 13, 11, METATILE_Cave_RockBarrier_Bottom, 1
	return

VictoryRoad_2F_EventScript_SetRockBarrier2::
	setmetatile 33, 16, METATILE_Cave_RockBarrier_Top, 1
	setmetatile 33, 17, METATILE_Cave_RockBarrier_Bottom, 1
	return

VictoryRoad_2F_EventScript_FloorSwitch1::
	lockall
	goto_if_eq VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER1, 100, VictoryRoad_2F_EventScript_FloorSwitch1AlreadyPressed
	setmetatile 13, 10, METATILE_Cave_Floor_Ledge_Top, 0
	setmetatile 13, 11, METATILE_Cave_Floor_Ledge_Bottom, 0
	playse SE_ICE_BREAK
	special DrawWholeMapView
	waitse
	copyobjectxytoperm LOCALID_VICTORY_ROAD_2F_BOULDER1
	setvar VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER1, 100
	releaseall
	end

VictoryRoad_2F_EventScript_FloorSwitch1AlreadyPressed::
	releaseall
	end

VictoryRoad_2F_EventScript_FloorSwitch2::
	lockall
	goto_if_eq VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER2, 100, VictoryRoad_2F_EventScript_FloorSwitch2AlreadyPressed
	setmetatile 33, 16, METATILE_Cave_Floor_Ledge_Top, 0
	setmetatile 33, 17, METATILE_Cave_Floor_Ledge_Bottom, 0
	playse SE_ICE_BREAK
	special DrawWholeMapView
	waitse
	copyobjectxytoperm LOCALID_VICTORY_ROAD_2F_BOULDER2
	setvar VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER2, 100
	releaseall
	end

VictoryRoad_2F_EventScript_FloorSwitch2AlreadyPressed::
	releaseall
	end

VictoryRoad_2F_EventScript_Dawson::
	trainerbattle_single TRAINER_POKEMANIAC_DAWSON, VictoryRoad_2F_Text_DawsonIntro, VictoryRoad_2F_Text_DawsonDefeat
	msgbox VictoryRoad_2F_Text_DawsonPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_2F_EventScript_Daisuke::
	trainerbattle_single TRAINER_BLACK_BELT_DAISUKE, VictoryRoad_2F_Text_DaisukeIntro, VictoryRoad_2F_Text_DaisukeDefeat
	msgbox VictoryRoad_2F_Text_DaisukePostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_2F_EventScript_Nelson::
	trainerbattle_single TRAINER_JUGGLER_NELSON, VictoryRoad_2F_Text_NelsonIntro, VictoryRoad_2F_Text_NelsonDefeat
	msgbox VictoryRoad_2F_Text_NelsonPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_2F_EventScript_Gregory::
	trainerbattle_single TRAINER_JUGGLER_GREGORY, VictoryRoad_2F_Text_GregoryIntro, VictoryRoad_2F_Text_GregoryDefeat
	msgbox VictoryRoad_2F_Text_GregoryPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_2F_EventScript_Vincent::
	trainerbattle_single TRAINER_TAMER_VINCENT, VictoryRoad_2F_Text_VincentIntro, VictoryRoad_2F_Text_VincentDefeat
	msgbox VictoryRoad_2F_Text_VincentPostBattle, MSGBOX_AUTOCLOSE
	end

@ LEAF is here once she has been beaten in MT. MOON, and stays.
VictoryRoad_2F_OnTransition::
	call_if_not_defeated TRAINER_LEAF_MT_MOON, VictoryRoad_2F_EventScript_HideLeaf
	end

VictoryRoad_2F_EventScript_HideLeaf::
	setflag FLAG_TEMP_5
	return

@ Pokémon Reclamation: LEAF's second battle, by the way out to the INDIGO PLATEAU (the project owner, 2026-12-24; it was
@ in the DARK CAVE), stronger, as freely taken or left. Beaten once, she battles again as often as asked (the project owner, 2026-12-27).
VictoryRoad_2F_EventScript_Leaf::
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_FEMALE
	goto_if_defeated TRAINER_LEAF_VICTORY_ROAD, VictoryRoad_2F_EventScript_LeafAgain
	msgbox VictoryRoad_2F_Text_LeafChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, VictoryRoad_2F_EventScript_LeafDeclined
	msgbox VictoryRoad_2F_Text_LeafAccepted
	trainerbattle_no_intro TRAINER_LEAF_VICTORY_ROAD, VictoryRoad_2F_Text_LeafDefeat
	lock
	faceplayer @ again: the battle let her go, and she would look around while talking
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox VictoryRoad_2F_Text_LeafAfter
	checkitemspace ITEM_NUGGET
	call_if_eq VAR_RESULT, TRUE, VictoryRoad_2F_EventScript_LeafGift
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox VictoryRoad_2F_Text_LeafGoodbye
	release
	end

VictoryRoad_2F_EventScript_LeafAgain::
	msgbox VictoryRoad_2F_Text_LeafAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, VictoryRoad_2F_EventScript_LeafDeclined
	msgbox VictoryRoad_2F_Text_LeafAccepted
	trainerbattle_no_intro TRAINER_LEAF_VICTORY_ROAD, VictoryRoad_2F_Text_LeafDefeat
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox VictoryRoad_2F_Text_LeafAgainAfter
	release
	end

VictoryRoad_2F_EventScript_LeafGift::
	giveitem ITEM_NUGGET
	return

VictoryRoad_2F_EventScript_LeafDeclined::
	msgbox VictoryRoad_2F_Text_LeafDeclined
	release
	end
