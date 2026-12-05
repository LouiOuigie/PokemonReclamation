@ Ecruteak City is not built yet: a guard on row 1 turns the player back (triggers (7..12,1));
@ remove him and his triggers and add the north connection when it is.
Route37_MapScripts::
	.byte 0

@ ---------------------------------------------------------------------------
@ Trainers. Levels are Crystal's +8 (docs/adr/0004); both have VS Seeker rematches. Crystal's
@ two ANN & ANNE trainers are one double battle here, as FireRed's twins are.
Route37_EventScript_Ann::
	trainerbattle_double TRAINER_TWINS_ANN_AND_ANNE, Route37_Text_AnnIntro, Route37_Text_AnnAnneDefeat, Route37_Text_AnnNotEnoughMons
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route37_EventScript_AnnRematch
	msgbox Route37_Text_AnnPostBattle, MSGBOX_AUTOCLOSE
	end

Route37_EventScript_AnnRematch::
	trainerbattle_rematch_double TRAINER_TWINS_ANN_AND_ANNE, Route37_Text_AnnIntro, Route37_Text_AnnAnneDefeat, Route37_Text_AnnNotEnoughMons
	msgbox Route37_Text_AnnPostBattle, MSGBOX_AUTOCLOSE
	end

Route37_EventScript_Anne::
	trainerbattle_double TRAINER_TWINS_ANN_AND_ANNE, Route37_Text_AnneIntro, Route37_Text_AnnAnneDefeat, Route37_Text_AnneNotEnoughMons
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route37_EventScript_AnneRematch
	msgbox Route37_Text_AnnePostBattle, MSGBOX_AUTOCLOSE
	end

Route37_EventScript_AnneRematch::
	trainerbattle_rematch_double TRAINER_TWINS_ANN_AND_ANNE, Route37_Text_AnneIntro, Route37_Text_AnnAnneDefeat, Route37_Text_AnneNotEnoughMons
	msgbox Route37_Text_AnnePostBattle, MSGBOX_AUTOCLOSE
	end

Route37_EventScript_Greg::
	trainerbattle_single TRAINER_PSYCHIC_GREG, Route37_Text_GregIntro, Route37_Text_GregDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route37_EventScript_GregRematch
	msgbox Route37_Text_GregPostBattle, MSGBOX_AUTOCLOSE
	end

Route37_EventScript_GregRematch::
	trainerbattle_rematch TRAINER_PSYCHIC_GREG, Route37_Text_GregIntro, Route37_Text_GregDefeat
	msgbox Route37_Text_GregPostBattle, MSGBOX_AUTOCLOSE
	end

@ ---------------------------------------------------------------------------
@ Sunny of Sunday is here every day for now (no clock yet) and gives the MAGNET once.
Route37_EventScript_Sunny::
	lock
	faceplayer
	goto_if_set FLAG_GOT_MAGNET_FROM_SUNNY, Route37_EventScript_SunnyAfter
	goto_if_set FLAG_MET_SUNNY, Route37_EventScript_SunnyGive
	msgbox Route37_Text_MeetSunny
	setflag FLAG_MET_SUNNY
Route37_EventScript_SunnyGive::
	msgbox Route37_Text_SunnyGivesGift
	checkitemspace ITEM_MAGNET
	goto_if_eq VAR_RESULT, FALSE, Route37_EventScript_ReleaseEnd
	giveitem_msg Route37_Text_ReceivedMagnet, ITEM_MAGNET
	setflag FLAG_GOT_MAGNET_FROM_SUNNY
	msgbox Route37_Text_SunnyGaveGift
	release
	end

Route37_EventScript_SunnyAfter::
	msgbox Route37_Text_SunnyAfter
Route37_EventScript_ReleaseEnd::
	release
	end

@ ---------------------------------------------------------------------------
Route37_EventScript_RouteSign::
	msgbox Route37_Text_RouteSign, MSGBOX_SIGN
	end

Route37_EventScript_EcruteakGuard::
	msgbox Route37_Text_EcruteakClosed, MSGBOX_NPC
	end

Route37_EventScript_EcruteakGuardStop::
	lockall
	applymovement LOCALID_ROUTE37_ECRUTEAK_GUARD, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	msgbox Route37_Text_EcruteakClosed
	closemessage
	applymovement LOCALID_ROUTE37_ECRUTEAK_GUARD, Common_Movement_WalkInPlaceFasterDown
	applymovement OBJ_EVENT_ID_PLAYER, Route34_Movement_StepBack
	waitmovement 0
	releaseall
	end
