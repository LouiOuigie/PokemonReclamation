Route46_MapScripts::
	.byte 0

Route46_EventScript_RouteSign::
	msgbox Route46_Text_RouteSign, MSGBOX_SIGN
	end

Route46_EventScript_FruitTree::
	msgbox Route46_Text_FruitTree, MSGBOX_SIGN
	end

Route46_EventScript_Bailey::
	trainerbattle_single TRAINER_HIKER_BAILEY, Route46_Text_BaileyIntro, Route46_Text_BaileyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route46_EventScript_BaileyRematch
	msgbox Route46_Text_BaileyPostBattle, MSGBOX_AUTOCLOSE
	end

Route46_EventScript_BaileyRematch::
	trainerbattle_rematch TRAINER_HIKER_BAILEY, Route46_Text_BaileyIntro, Route46_Text_BaileyDefeat
	msgbox Route46_Text_BaileyPostBattle, MSGBOX_AUTOCLOSE
	end

Route46_EventScript_Ted::
	trainerbattle_single TRAINER_CAMPER_TED, Route46_Text_TedIntro, Route46_Text_TedDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route46_EventScript_TedRematch
	msgbox Route46_Text_TedPostBattle, MSGBOX_AUTOCLOSE
	end

Route46_EventScript_TedRematch::
	trainerbattle_rematch TRAINER_CAMPER_TED, Route46_Text_TedIntro, Route46_Text_TedDefeat
	msgbox Route46_Text_TedPostBattle, MSGBOX_AUTOCLOSE
	end

@ ERIN, Crystal's phone rematch, is a VS Seeker rematch here.
Route46_EventScript_Erin::
	trainerbattle_single TRAINER_PICNICKER_ERIN, Route46_Text_ErinIntro, Route46_Text_ErinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route46_EventScript_ErinRematch
	msgbox Route46_Text_ErinPostBattle, MSGBOX_AUTOCLOSE
	end

Route46_EventScript_ErinRematch::
	trainerbattle_rematch TRAINER_PICNICKER_ERIN, Route46_Text_ErinIntro, Route46_Text_ErinDefeat
	msgbox Route46_Text_ErinPostBattle, MSGBOX_AUTOCLOSE
	end
