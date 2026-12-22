Route42_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Route42_OnTransition
	.byte 0

@ Suicune waits here once it has run from Cianwood (VAR_MAP_SCENE_CIANWOOD_CITY 1), until the player
@ has seen it here (VAR_MAP_SCENE_ROUTE42 1; then it waits on Route 36). Crystal's loop: Cianwood,
@ Route 42, Route 36, Cianwood again..., until the player battles it in the Tin Tower (ROUTE42 2).
Route42_OnTransition::
	setflag FLAG_HIDE_ROUTE42_SUICUNE
	goto_if_ne VAR_MAP_SCENE_CIANWOOD_CITY, 1, Route42_EventScript_End
	goto_if_ne VAR_MAP_SCENE_ROUTE42, 0, Route42_EventScript_End
	clearflag FLAG_HIDE_ROUTE42_SUICUNE
Route42_EventScript_End::
	end

@ A step trigger with nothing to do must still release: a bare `end` leaves the step unfinished and
@ the trigger fires again every frame (the game freezes). tools/reclamation.py lint checks for it.
Route42_EventScript_Release::
	releaseall
	end

Route42_EventScript_Tully::
	trainerbattle_single TRAINER_FISHERMAN_TULLY, Route42_Text_TullyIntro, Route42_Text_TullyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route42_EventScript_TullyRematch
	msgbox Route42_Text_TullyPostBattle, MSGBOX_AUTOCLOSE
	end

Route42_EventScript_TullyRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_TULLY, Route42_Text_TullyIntro, Route42_Text_TullyDefeat
	msgbox Route42_Text_TullyPostBattle, MSGBOX_AUTOCLOSE
	end

Route42_EventScript_Benjamin::
	trainerbattle_single TRAINER_HIKER_BENJAMIN, Route42_Text_BenjaminIntro, Route42_Text_BenjaminDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route42_EventScript_BenjaminRematch
	msgbox Route42_Text_BenjaminPostBattle, MSGBOX_AUTOCLOSE
	end

Route42_EventScript_BenjaminRematch::
	trainerbattle_rematch TRAINER_HIKER_BENJAMIN, Route42_Text_BenjaminIntro, Route42_Text_BenjaminDefeat
	msgbox Route42_Text_BenjaminPostBattle, MSGBOX_AUTOCLOSE
	end

Route42_EventScript_Shane::
	trainerbattle_single TRAINER_POKEMANIAC_SHANE, Route42_Text_ShaneIntro, Route42_Text_ShaneDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route42_EventScript_ShaneRematch
	msgbox Route42_Text_ShanePostBattle, MSGBOX_AUTOCLOSE
	end

Route42_EventScript_ShaneRematch::
	trainerbattle_rematch TRAINER_POKEMANIAC_SHANE, Route42_Text_ShaneIntro, Route42_Text_ShaneDefeat
	msgbox Route42_Text_ShanePostBattle, MSGBOX_AUTOCLOSE
	end

Route42_EventScript_Sign1::
	msgbox Route42_Text_Sign1, MSGBOX_SIGN
	end

Route42_EventScript_MtMortarSign1::
	msgbox Route42_Text_MtMortarSign1, MSGBOX_SIGN
	end

Route42_EventScript_MtMortarSign2::
	msgbox Route42_Text_MtMortarSign2, MSGBOX_SIGN
	end

Route42_EventScript_Sign2::
	msgbox Route42_Text_Sign2, MSGBOX_SIGN
	end

Route42_EventScript_Suicune::
	goto_if_eq VAR_MAP_SCENE_CIANWOOD_CITY, 0, Route42_EventScript_Release
	lockall
	playse SE_PIN
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	delay 15
	playse SE_WARP_OUT
	applymovement LOCALID_ROUTE42_SUICUNE, Route42_Movement_SuicuneBoundsAway
	waitmovement 0
	removeobject LOCALID_ROUTE42_SUICUNE
	setflag FLAG_HIDE_ROUTE42_SUICUNE
	setvar VAR_MAP_SCENE_ROUTE42, 1
	delay 10
	releaseall
	end

@ Crystal's three fast jumps up and three right, over the trees.
Route42_Movement_SuicuneBoundsAway::
	jump_up
	jump_up
	jump_up
	jump_right
	jump_right
	jump_right
	step_end
