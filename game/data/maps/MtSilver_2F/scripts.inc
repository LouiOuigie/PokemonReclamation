MtSilver_2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MtSilver_2F_OnTransition
	.byte 0

MtSilver_2F_OnTransition::
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 2, MtSilver_2F_EventScript_MayStandsAside
	end

MtSilver_2F_EventScript_MayStandsAside::
	setobjectxyperm LOCALID_MT_SILVER_MAY, 12, 6
	return

@ She stands in front of the way to Room 3, and turns to the side the player comes from.
MtSilver_2F_EventScript_MayFromLeft::
	lockall
	applymovement LOCALID_MT_SILVER_MAY, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	goto MtSilver_2F_EventScript_MayBattle

MtSilver_2F_EventScript_MayFromRight::
	lockall
	applymovement LOCALID_MT_SILVER_MAY, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	goto MtSilver_2F_EventScript_MayBattle

MtSilver_2F_EventScript_MayFromBelow::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
MtSilver_2F_EventScript_MayBattle::
	textcolor NPC_TEXT_COLOR_FEMALE
	playse SE_PIN
	applymovement LOCALID_MT_SILVER_MAY, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_MT_SILVER_MAY, Common_Movement_Delay48
	waitmovement 0
	msgbox MtSilver_2F_Text_MayIntro
	call_if_eq VAR_STARTER_MON, 0, MtSilver_2F_EventScript_MayBulbasaur
	call_if_eq VAR_STARTER_MON, 1, MtSilver_2F_EventScript_MaySquirtle
	call_if_eq VAR_STARTER_MON, 2, MtSilver_2F_EventScript_MayCharmander
	setvar VAR_MAP_SCENE_MT_SILVER, 2
	msgbox MtSilver_2F_Text_MayAfter
	closemessage
	call EventScript_OutOfCenterPartyHeal
	getplayerxy VAR_0x8004, VAR_0x8005
	call_if_eq VAR_0x8004, 12, MtSilver_2F_EventScript_MayStepsLeft
	call_if_ne VAR_0x8004, 12, MtSilver_2F_EventScript_MayStepsRight
	msgbox MtSilver_2F_Text_MayLater
	copyobjectxytoperm LOCALID_MT_SILVER_MAY
	releaseall
	end

MtSilver_2F_EventScript_MayStepsLeft::
	applymovement LOCALID_MT_SILVER_MAY, MtSilver_2F_Movement_MayStepsLeft
	waitmovement 0
	return

MtSilver_2F_EventScript_MayStepsRight::
	applymovement LOCALID_MT_SILVER_MAY, MtSilver_2F_Movement_MayStepsRight
	waitmovement 0
	return

MtSilver_2F_EventScript_MayBulbasaur::
	trainerbattle_no_intro TRAINER_MAY_MT_SILVER_BULBASAUR, MtSilver_2F_Text_MayDefeat
	return

MtSilver_2F_EventScript_MaySquirtle::
	trainerbattle_no_intro TRAINER_MAY_MT_SILVER_SQUIRTLE, MtSilver_2F_Text_MayDefeat
	return

MtSilver_2F_EventScript_MayCharmander::
	trainerbattle_no_intro TRAINER_MAY_MT_SILVER_CHARMANDER, MtSilver_2F_Text_MayDefeat
	return

@ Beaten once, she battles again as often as asked: five levels higher once BLUE is beaten (StrengthenMastersLeagueParty).
MtSilver_2F_EventScript_May::
	lock
	faceplayer
	call_if_lt VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_2F_EventScript_MayAsksFirst
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_2F_EventScript_MayAsks
	goto_if_eq VAR_RESULT, NO, MtSilver_2F_EventScript_MayNotNow
	msgbox MtSilver_2F_Text_MayAgainYes
	call_if_eq VAR_STARTER_MON, 0, MtSilver_2F_EventScript_MayBulbasaur
	call_if_eq VAR_STARTER_MON, 1, MtSilver_2F_EventScript_MaySquirtle
	call_if_eq VAR_STARTER_MON, 2, MtSilver_2F_EventScript_MayCharmander
	msgbox MtSilver_2F_Text_MayAgainAfter
	release
	end

MtSilver_2F_EventScript_MayAsksFirst::
	msgbox MtSilver_2F_Text_MayAgainFirst, MSGBOX_YESNO
	return

MtSilver_2F_EventScript_MayAsks::
	msgbox MtSilver_2F_Text_MayAgain, MSGBOX_YESNO
	return

MtSilver_2F_EventScript_MayNotNow::
	call_if_lt VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_2F_EventScript_MaySaysGoOn
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_2F_EventScript_MaySaysNotNow
	release
	end

MtSilver_2F_EventScript_MaySaysGoOn::
	msgbox MtSilver_2F_Text_MayLater
	return

MtSilver_2F_EventScript_MaySaysNotNow::
	msgbox MtSilver_2F_Text_MayNotNow
	return

MtSilver_2F_Movement_MayStepsLeft::
	walk_left
	walk_in_place_faster_right
	step_end

MtSilver_2F_Movement_MayStepsRight::
	walk_right
	walk_in_place_faster_left
	step_end

MtSilver_2F_EventScript_Gary::
	trainerbattle_single TRAINER_COOLTRAINER_GARY, MtSilver_2F_Text_GaryIntro, MtSilver_2F_Text_GaryDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtSilver_2F_EventScript_GaryRematch
	msgbox MtSilver_2F_Text_GaryPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_2F_EventScript_GaryRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_GARY, MtSilver_2F_Text_GaryIntro, MtSilver_2F_Text_GaryDefeat
	msgbox MtSilver_2F_Text_GaryPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_2F_EventScript_Ysolde::
	trainerbattle_single TRAINER_CHANNELER_YSOLDE, MtSilver_2F_Text_YsoldeIntro, MtSilver_2F_Text_YsoldeDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtSilver_2F_EventScript_YsoldeRematch
	msgbox MtSilver_2F_Text_YsoldePostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_2F_EventScript_YsoldeRematch::
	trainerbattle_rematch TRAINER_CHANNELER_YSOLDE, MtSilver_2F_Text_YsoldeIntro, MtSilver_2F_Text_YsoldeDefeat
	msgbox MtSilver_2F_Text_YsoldePostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_2F_EventScript_Toru::
	trainerbattle_single TRAINER_COOLTRAINER_TORU, MtSilver_2F_Text_ToruIntro, MtSilver_2F_Text_ToruDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtSilver_2F_EventScript_ToruRematch
	msgbox MtSilver_2F_Text_ToruPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_2F_EventScript_ToruRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_TORU, MtSilver_2F_Text_ToruIntro, MtSilver_2F_Text_ToruDefeat
	msgbox MtSilver_2F_Text_ToruPostBattle, MSGBOX_AUTOCLOSE
	end
