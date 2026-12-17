VictoryRoad_Johto_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, VictoryRoad_Johto_OnTransition
	.byte 0

@ GOLD is out of sight until his scene brings him in
VictoryRoad_Johto_OnTransition::
	setflag FLAG_HIDE_VICTORY_ROAD_GOLD
	end

@ Crystal's Victory Road has no trainers; these seven are this project's (ADR 0009: 54-56).
VictoryRoad_Johto_EventScript_Vince::
	trainerbattle_single TRAINER_COOLTRAINER_VINCE, VictoryRoad_Johto_Text_VinceIntro, VictoryRoad_Johto_Text_VinceDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, VictoryRoad_Johto_EventScript_VinceRematch
	msgbox VictoryRoad_Johto_Text_VincePostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_VinceRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_VINCE, VictoryRoad_Johto_Text_VinceIntro, VictoryRoad_Johto_Text_VinceDefeat
	msgbox VictoryRoad_Johto_Text_VincePostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_Tessa::
	trainerbattle_single TRAINER_COOLTRAINER_TESSA, VictoryRoad_Johto_Text_TessaIntro, VictoryRoad_Johto_Text_TessaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, VictoryRoad_Johto_EventScript_TessaRematch
	msgbox VictoryRoad_Johto_Text_TessaPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_TessaRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_TESSA, VictoryRoad_Johto_Text_TessaIntro, VictoryRoad_Johto_Text_TessaDefeat
	msgbox VictoryRoad_Johto_Text_TessaPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_Rowan::
	trainerbattle_single TRAINER_BLACK_BELT_ROWAN, VictoryRoad_Johto_Text_RowanIntro, VictoryRoad_Johto_Text_RowanDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, VictoryRoad_Johto_EventScript_RowanRematch
	msgbox VictoryRoad_Johto_Text_RowanPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_RowanRematch::
	trainerbattle_rematch TRAINER_BLACK_BELT_ROWAN, VictoryRoad_Johto_Text_RowanIntro, VictoryRoad_Johto_Text_RowanDefeat
	msgbox VictoryRoad_Johto_Text_RowanPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_Oswin::
	trainerbattle_single TRAINER_PSYCHIC_OSWIN, VictoryRoad_Johto_Text_OswinIntro, VictoryRoad_Johto_Text_OswinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, VictoryRoad_Johto_EventScript_OswinRematch
	msgbox VictoryRoad_Johto_Text_OswinPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_OswinRematch::
	trainerbattle_rematch TRAINER_PSYCHIC_OSWIN, VictoryRoad_Johto_Text_OswinIntro, VictoryRoad_Johto_Text_OswinDefeat
	msgbox VictoryRoad_Johto_Text_OswinPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_Marcus::
	trainerbattle_single TRAINER_COOLTRAINER_MARCUS, VictoryRoad_Johto_Text_MarcusIntro, VictoryRoad_Johto_Text_MarcusDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, VictoryRoad_Johto_EventScript_MarcusRematch
	msgbox VictoryRoad_Johto_Text_MarcusPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_MarcusRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_MARCUS, VictoryRoad_Johto_Text_MarcusIntro, VictoryRoad_Johto_Text_MarcusDefeat
	msgbox VictoryRoad_Johto_Text_MarcusPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_Nadia::
	trainerbattle_single TRAINER_COOLTRAINER_NADIA, VictoryRoad_Johto_Text_NadiaIntro, VictoryRoad_Johto_Text_NadiaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, VictoryRoad_Johto_EventScript_NadiaRematch
	msgbox VictoryRoad_Johto_Text_NadiaPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_NadiaRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_NADIA, VictoryRoad_Johto_Text_NadiaIntro, VictoryRoad_Johto_Text_NadiaDefeat
	msgbox VictoryRoad_Johto_Text_NadiaPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_Oscar::
	trainerbattle_single TRAINER_HIKER_OSCAR, VictoryRoad_Johto_Text_OscarIntro, VictoryRoad_Johto_Text_OscarDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, VictoryRoad_Johto_EventScript_OscarRematch
	msgbox VictoryRoad_Johto_Text_OscarPostBattle, MSGBOX_AUTOCLOSE
	end

VictoryRoad_Johto_EventScript_OscarRematch::
	trainerbattle_rematch TRAINER_HIKER_OSCAR, VictoryRoad_Johto_Text_OscarIntro, VictoryRoad_Johto_Text_OscarDefeat
	msgbox VictoryRoad_Johto_Text_OscarPostBattle, MSGBOX_AUTOCLOSE
	end

@ GOLD's fourth battle, where Crystal has Silver's: he catches the player up at the north mouth
@ (the project owner's scene, 2026-12-08; Silver is the Champion, ADR 0009). A loss whites out.
@ Afterwards he walks out ahead and waits in the Plateau's POKeMON CENTER.
.macro victory_road_gold side:req, come:req, leave:req
	.global VictoryRoad_Johto_EventScript_Gold\side
VictoryRoad_Johto_EventScript_Gold\side\():
	lockall
	clearflag FLAG_HIDE_VICTORY_ROAD_GOLD
	addobject LOCALID_VICTORY_ROAD_GOLD
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VictoryRoad_Johto_Text_GoldWaitUp
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	applymovement LOCALID_VICTORY_ROAD_GOLD, \come
	waitmovement 0
	call VictoryRoad_Johto_EventScript_GoldBattle
	applymovement LOCALID_VICTORY_ROAD_GOLD, \leave
	waitmovement 0
	goto VictoryRoad_Johto_EventScript_GoldGone
.endm

	victory_road_gold Left, VictoryRoad_Johto_Movement_GoldComeLeft, VictoryRoad_Johto_Movement_GoldLeaveFromLeft
	victory_road_gold Right, VictoryRoad_Johto_Movement_GoldComeRight, VictoryRoad_Johto_Movement_GoldLeaveFromRight

VictoryRoad_Johto_EventScript_GoldBattle::
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VictoryRoad_Johto_Text_GoldChallenge
	call_if_eq VAR_JOHTO_STARTER, 0, VictoryRoad_Johto_EventScript_GoldTotodile
	call_if_eq VAR_JOHTO_STARTER, 1, VictoryRoad_Johto_EventScript_GoldChikorita
	call_if_eq VAR_JOHTO_STARTER, 2, VictoryRoad_Johto_EventScript_GoldCyndaquil
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VictoryRoad_Johto_Text_GoldAfterBattle
	closemessage
	return

VictoryRoad_Johto_EventScript_GoldGone::
	playse SE_EXIT
	removeobject LOCALID_VICTORY_ROAD_GOLD
	setflag FLAG_HIDE_VICTORY_ROAD_GOLD
	setvar VAR_MAP_SCENE_VICTORY_ROAD_JOHTO, 1
	releaseall
	end

VictoryRoad_Johto_EventScript_GoldTotodile::
	trainerbattle_no_intro TRAINER_GOLD_VICTORY_ROAD_TOTODILE, VictoryRoad_Johto_Text_GoldDefeat
	return

VictoryRoad_Johto_EventScript_GoldChikorita::
	trainerbattle_no_intro TRAINER_GOLD_VICTORY_ROAD_CHIKORITA, VictoryRoad_Johto_Text_GoldDefeat
	return

VictoryRoad_Johto_EventScript_GoldCyndaquil::
	trainerbattle_no_intro TRAINER_GOLD_VICTORY_ROAD_CYNDAQUIL, VictoryRoad_Johto_Text_GoldDefeat
	return

@ GOLD starts at (14,12). The player stands at (13,9) or (14,9), facing down.
VictoryRoad_Johto_Movement_GoldComeLeft:
	walk_fast_up
	walk_fast_up
	walk_fast_left
	walk_in_place_faster_up
	step_end

VictoryRoad_Johto_Movement_GoldComeRight:
	walk_fast_up
	walk_fast_up
	step_end

@ round the player and out of the mouth (14,6)
VictoryRoad_Johto_Movement_GoldLeaveFromLeft:
	walk_right
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

VictoryRoad_Johto_Movement_GoldLeaveFromRight:
	walk_left
	walk_up
	walk_up
	walk_up
	walk_right
	walk_up
	step_end
