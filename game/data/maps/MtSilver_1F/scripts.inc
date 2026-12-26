MtSilver_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MtSilver_1F_OnTransition
	.byte 0

MtSilver_1F_OnTransition::
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 1, MtSilver_1F_EventScript_BrendanStandsAside
	end

MtSilver_1F_EventScript_BrendanStandsAside::
	setobjectxyperm LOCALID_MT_SILVER_BRENDAN, 14, 3
	return

@ He guards the way to Room 2. Beaten, he stands aside and the player's team is healed, as in CELADON.
MtSilver_1F_EventScript_BrendanLeft::
	lockall
	call MtSilver_1F_EventScript_BrendanSeesPlayer
	applymovement LOCALID_MT_SILVER_BRENDAN, MtSilver_1F_Movement_BrendanDownLeft
	waitmovement 0
	goto MtSilver_1F_EventScript_BrendanBattle

MtSilver_1F_EventScript_BrendanRight::
	lockall
	call MtSilver_1F_EventScript_BrendanSeesPlayer
	applymovement LOCALID_MT_SILVER_BRENDAN, MtSilver_1F_Movement_WalkDown
	waitmovement 0
MtSilver_1F_EventScript_BrendanBattle::
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox MtSilver_1F_Text_BrendanIntro
	call_if_eq VAR_STARTER_MON, 0, MtSilver_1F_EventScript_BrendanBulbasaur
	call_if_eq VAR_STARTER_MON, 1, MtSilver_1F_EventScript_BrendanSquirtle
	call_if_eq VAR_STARTER_MON, 2, MtSilver_1F_EventScript_BrendanCharmander
	setvar VAR_MAP_SCENE_MT_SILVER, 1
	msgbox MtSilver_1F_Text_BrendanAfter
	closemessage
	call EventScript_OutOfCenterPartyHeal
	getplayerxy VAR_0x8004, VAR_0x8005
	call_if_eq VAR_0x8004, 15, MtSilver_1F_EventScript_BrendanStepsLeft
	msgbox MtSilver_1F_Text_BrendanLater
	copyobjectxytoperm LOCALID_MT_SILVER_BRENDAN
	releaseall
	end

MtSilver_1F_EventScript_BrendanStepsLeft::
	applymovement LOCALID_MT_SILVER_BRENDAN, MtSilver_1F_Movement_BrendanStepsLeft
	waitmovement 0
	return

MtSilver_1F_EventScript_BrendanSeesPlayer::
	textcolor NPC_TEXT_COLOR_MALE
	playse SE_PIN
	applymovement LOCALID_MT_SILVER_BRENDAN, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_MT_SILVER_BRENDAN, Common_Movement_Delay48
	waitmovement 0
	return

MtSilver_1F_EventScript_BrendanBulbasaur::
	trainerbattle_no_intro TRAINER_BRENDAN_MT_SILVER_BULBASAUR, MtSilver_1F_Text_BrendanDefeat
	return

MtSilver_1F_EventScript_BrendanSquirtle::
	trainerbattle_no_intro TRAINER_BRENDAN_MT_SILVER_SQUIRTLE, MtSilver_1F_Text_BrendanDefeat
	return

MtSilver_1F_EventScript_BrendanCharmander::
	trainerbattle_no_intro TRAINER_BRENDAN_MT_SILVER_CHARMANDER, MtSilver_1F_Text_BrendanDefeat
	return

@ Beaten once, he battles again as often as asked: five levels higher once BLUE is beaten (StrengthenMastersLeagueParty).
MtSilver_1F_EventScript_Brendan::
	lock
	faceplayer
	call_if_lt VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_1F_EventScript_BrendanAsksFirst
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_1F_EventScript_BrendanAsks
	goto_if_eq VAR_RESULT, NO, MtSilver_1F_EventScript_BrendanNotNow
	msgbox MtSilver_1F_Text_BrendanAgainYes
	call_if_eq VAR_STARTER_MON, 0, MtSilver_1F_EventScript_BrendanBulbasaur
	call_if_eq VAR_STARTER_MON, 1, MtSilver_1F_EventScript_BrendanSquirtle
	call_if_eq VAR_STARTER_MON, 2, MtSilver_1F_EventScript_BrendanCharmander
	msgbox MtSilver_1F_Text_BrendanAgainAfter
	release
	end

MtSilver_1F_EventScript_BrendanAsksFirst::
	msgbox MtSilver_1F_Text_BrendanAgainFirst, MSGBOX_YESNO
	return

MtSilver_1F_EventScript_BrendanAsks::
	msgbox MtSilver_1F_Text_BrendanAgain, MSGBOX_YESNO
	return

MtSilver_1F_EventScript_BrendanNotNow::
	call_if_lt VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_1F_EventScript_BrendanSaysGoOn
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_1F_EventScript_BrendanSaysNotNow
	release
	end

MtSilver_1F_EventScript_BrendanSaysGoOn::
	msgbox MtSilver_1F_Text_BrendanLater
	return

MtSilver_1F_EventScript_BrendanSaysNotNow::
	msgbox MtSilver_1F_Text_BrendanNotNow
	return

MtSilver_1F_Movement_BrendanDownLeft::
	walk_down
	walk_left
	walk_in_place_faster_down
	step_end

MtSilver_1F_Movement_BrendanStepsLeft::
	walk_left
	walk_in_place_faster_down
	step_end

MtSilver_1F_EventScript_Bram::
	trainerbattle_single TRAINER_HIKER_BRAM, MtSilver_1F_Text_BramIntro, MtSilver_1F_Text_BramDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtSilver_1F_EventScript_BramRematch
	msgbox MtSilver_1F_Text_BramPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_1F_EventScript_BramRematch::
	trainerbattle_rematch TRAINER_HIKER_BRAM, MtSilver_1F_Text_BramIntro, MtSilver_1F_Text_BramDefeat
	msgbox MtSilver_1F_Text_BramPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_1F_EventScript_Kaz::
	trainerbattle_single TRAINER_COOLTRAINER_KAZ, MtSilver_1F_Text_KazIntro, MtSilver_1F_Text_KazDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtSilver_1F_EventScript_KazRematch
	msgbox MtSilver_1F_Text_KazPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_1F_EventScript_KazRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_KAZ, MtSilver_1F_Text_KazIntro, MtSilver_1F_Text_KazDefeat
	msgbox MtSilver_1F_Text_KazPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_1F_EventScript_Gideon::
	trainerbattle_single TRAINER_POKEMANIAC_GIDEON, MtSilver_1F_Text_GideonIntro, MtSilver_1F_Text_GideonDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtSilver_1F_EventScript_GideonRematch
	msgbox MtSilver_1F_Text_GideonPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_1F_EventScript_GideonRematch::
	trainerbattle_rematch TRAINER_POKEMANIAC_GIDEON, MtSilver_1F_Text_GideonIntro, MtSilver_1F_Text_GideonDefeat
	msgbox MtSilver_1F_Text_GideonPostBattle, MSGBOX_AUTOCLOSE
	end

MtSilver_1F_Movement_WalkDown::
	walk_down
	step_end
