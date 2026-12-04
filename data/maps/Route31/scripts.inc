Route31_MapScripts::
	.byte 0

Route31_EventScript_SleepyMan::
	msgbox Route31_Text_SleepyMan, MSGBOX_NPC
	end

Route31_EventScript_Youngster::
	msgbox Route31_Text_GoodMonInDarkCave, MSGBOX_NPC
	end

Route31_EventScript_CooltrainerM::
	msgbox Route31_Text_IfMonCouldLightItUp, MSGBOX_NPC
	end

Route31_EventScript_RouteSign::
	msgbox Route31_Text_RouteSign, MSGBOX_SIGN
	end

Route31_EventScript_DarkCaveSign::
	msgbox Route31_Text_DarkCaveSign, MSGBOX_SIGN
	end

Route31_EventScript_DarkCaveMouth::
	msgbox Route31_Text_DarkCaveMouth, MSGBOX_SIGN
	end

Route31_EventScript_FruitTree::
	msgbox Route31_Text_FruitTree, MSGBOX_SIGN
	end

Route31_EventScript_Wade::
	trainerbattle_single TRAINER_BUG_CATCHER_WADE, Route31_Text_WadeIntro, Route31_Text_WadeDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route31_EventScript_WadeRematch
	msgbox Route31_Text_WadePostBattle, MSGBOX_AUTOCLOSE
	end

Route31_EventScript_WadeRematch::
	trainerbattle_rematch TRAINER_BUG_CATCHER_WADE, Route31_Text_WadeRematchIntro, Route31_Text_WadeDefeat
	msgbox Route31_Text_WadePostBattle, MSGBOX_AUTOCLOSE
	end
