Route33_MapScripts::
	.byte 0

Route33_EventScript_Lass::
	msgbox Route33_Text_FinallyGotThroughCave, MSGBOX_NPC
	end

Route33_EventScript_RouteSign::
	msgbox Route33_Text_RouteSign, MSGBOX_SIGN
	end

Route33_EventScript_FruitTree::
	msgbox Route33_Text_FruitTree, MSGBOX_SIGN
	end

Route33_EventScript_Anthony::
	trainerbattle_single TRAINER_HIKER_ANTHONY, Route33_Text_AnthonyIntro, Route33_Text_AnthonyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route33_EventScript_AnthonyRematch
	msgbox Route33_Text_AnthonyPostBattle, MSGBOX_AUTOCLOSE
	end

Route33_EventScript_AnthonyRematch::
	trainerbattle_rematch TRAINER_HIKER_ANTHONY, Route33_Text_AnthonyRematchIntro, Route33_Text_AnthonyDefeat
	msgbox Route33_Text_AnthonyPostBattle, MSGBOX_AUTOCLOSE
	end
