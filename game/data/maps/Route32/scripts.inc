Route32_MapScripts::
	.byte 0

Route32_EventScript_SlowpokeTailSalesman::
	msgbox Route32_Text_SlowpokeTail, MSGBOX_NPC
	end

Route32_EventScript_RouteSign::
	msgbox Route32_Text_RouteSign, MSGBOX_SIGN
	end

Route32_EventScript_UnionCaveSign::
	msgbox Route32_Text_UnionCaveSign, MSGBOX_SIGN
	end

Route32_EventScript_Albert::
	trainerbattle_single TRAINER_YOUNGSTER_ALBERT, Route32_Text_AlbertIntro, Route32_Text_AlbertDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_AlbertRematch
	msgbox Route32_Text_AlbertPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_AlbertRematch::
	trainerbattle_rematch TRAINER_YOUNGSTER_ALBERT, Route32_Text_AlbertRematchIntro, Route32_Text_AlbertDefeat
	msgbox Route32_Text_AlbertPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_Liz::
	trainerbattle_single TRAINER_PICNICKER_LIZ, Route32_Text_LizIntro, Route32_Text_LizDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_LizRematch
	msgbox Route32_Text_LizPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_LizRematch::
	trainerbattle_rematch TRAINER_PICNICKER_LIZ, Route32_Text_LizRematchIntro, Route32_Text_LizDefeat
	msgbox Route32_Text_LizPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_Roland::
	trainerbattle_single TRAINER_CAMPER_ROLAND, Route32_Text_RolandIntro, Route32_Text_RolandDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_RolandRematch
	msgbox Route32_Text_RolandPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_RolandRematch::
	trainerbattle_rematch TRAINER_CAMPER_ROLAND, Route32_Text_RolandRematchIntro, Route32_Text_RolandDefeat
	msgbox Route32_Text_RolandPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_Justin::
	trainerbattle_single TRAINER_FISHERMAN_JUSTIN, Route32_Text_JustinIntro, Route32_Text_JustinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_JustinRematch
	msgbox Route32_Text_JustinPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_JustinRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_JUSTIN, Route32_Text_JustinRematchIntro, Route32_Text_JustinDefeat
	msgbox Route32_Text_JustinPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_Henry::
	trainerbattle_single TRAINER_FISHERMAN_HENRY, Route32_Text_HenryIntro, Route32_Text_HenryDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_HenryRematch
	msgbox Route32_Text_HenryPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_HenryRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_HENRY, Route32_Text_HenryRematchIntro, Route32_Text_HenryDefeat
	msgbox Route32_Text_HenryPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_Ralph::
	trainerbattle_single TRAINER_FISHERMAN_RALPH, Route32_Text_RalphIntro, Route32_Text_RalphDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_RalphRematch
	msgbox Route32_Text_RalphPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_RalphRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_RALPH, Route32_Text_RalphRematchIntro, Route32_Text_RalphDefeat
	msgbox Route32_Text_RalphPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_Gordon::
	trainerbattle_single TRAINER_YOUNGSTER_GORDON, Route32_Text_GordonIntro, Route32_Text_GordonDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_GordonRematch
	msgbox Route32_Text_GordonPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_GordonRematch::
	trainerbattle_rematch TRAINER_YOUNGSTER_GORDON, Route32_Text_GordonRematchIntro, Route32_Text_GordonDefeat
	msgbox Route32_Text_GordonPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_Peter::
	trainerbattle_single TRAINER_BIRD_KEEPER_PETER, Route32_Text_PeterIntro, Route32_Text_PeterDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route32_EventScript_PeterRematch
	msgbox Route32_Text_PeterPostBattle, MSGBOX_AUTOCLOSE
	end

Route32_EventScript_PeterRematch::
	trainerbattle_rematch TRAINER_BIRD_KEEPER_PETER, Route32_Text_PeterRematchIntro, Route32_Text_PeterDefeat
	msgbox Route32_Text_PeterPostBattle, MSGBOX_AUTOCLOSE
	end

@ The man at the top of the route. Until the player has the Zephyr Badge
@ (VAR_MAP_SCENE_VIOLET_CITY is still 0) he turns them back at (10, 8) and
@ (11, 8); afterwards he hands over a Miracle Seed, as in Crystal.
Route32_EventScript_Blocker::
	lock
	faceplayer
	goto_if_unset FLAG_JOHTO_BADGE01_GET, Route32_EventScript_BlockerNoBadge
	goto_if_set FLAG_GOT_MIRACLE_SEED_ROUTE32, Route32_EventScript_BlockerAfterSeed
	msgbox Route32_Text_BlockerHaveThis
	checkitemspace ITEM_MIRACLE_SEED
	goto_if_eq VAR_RESULT, FALSE, Route32_EventScript_BlockerNoRoom
	giveitem_msg Route32_Text_ReceivedMiracleSeed, ITEM_MIRACLE_SEED
	setflag FLAG_GOT_MIRACLE_SEED_ROUTE32
Route32_EventScript_BlockerAfterSeed::
	msgbox Route32_Text_BlockerAfterSeed
	release
	end

Route32_EventScript_BlockerNoRoom::
	msgbox Route32_Text_BlockerNoRoom
	release
	end

Route32_EventScript_BlockerNoBadge::
	msgbox Route32_Text_BlockerGoToGym
	release
	end

Route32_EventScript_BlockerStopsPlayer::
	lockall
	applymovement LOCALID_ROUTE32_BLOCKER, Common_Movement_ExclamationMark
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox Route32_Text_BlockerGoToGym
	closemessage
	applymovement LOCALID_PLAYER, Route32_Movement_PlayerStepsBack
	waitmovement 0
	releaseall
	end

Route32_Movement_PlayerStepsBack::
	walk_up
	step_end
