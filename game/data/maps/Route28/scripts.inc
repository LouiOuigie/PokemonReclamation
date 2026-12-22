Route28_MapScripts::
	.byte 0

Route28_EventScript_Sign::
	msgbox Route28_Text_Sign, MSGBOX_SIGN
	end

Route28_EventScript_Corwin::
	trainerbattle_single TRAINER_COOLTRAINER_CORWIN, Route28_Text_CorwinIntro, Route28_Text_CorwinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route28_EventScript_CorwinRematch
	msgbox Route28_Text_CorwinPostBattle, MSGBOX_AUTOCLOSE
	end

Route28_EventScript_CorwinRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_CORWIN, Route28_Text_CorwinIntro, Route28_Text_CorwinDefeat
	msgbox Route28_Text_CorwinPostBattle, MSGBOX_AUTOCLOSE
	end

Route28_EventScript_Sabine::
	trainerbattle_single TRAINER_COOLTRAINER_SABINE, Route28_Text_SabineIntro, Route28_Text_SabineDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route28_EventScript_SabineRematch
	msgbox Route28_Text_SabinePostBattle, MSGBOX_AUTOCLOSE
	end

Route28_EventScript_SabineRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_SABINE, Route28_Text_SabineIntro, Route28_Text_SabineDefeat
	msgbox Route28_Text_SabinePostBattle, MSGBOX_AUTOCLOSE
	end
