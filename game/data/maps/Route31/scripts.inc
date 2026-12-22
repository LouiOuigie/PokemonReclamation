Route31_MapScripts::
	.byte 0

@ Randy's friend (Route 35 gate): takes Kenya, as in Crystal, and gives TM50 (Gen 3's TM50,
@ the same-number rule).
Route31_EventScript_SleepyMan::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM50_FROM_ROUTE31_MAN, Route31_EventScript_SleepyManDescribeTM
	goto_if_set FLAG_GAVE_KENYA, Route31_EventScript_SleepyManGiveTM
	goto_if_set FLAG_GOT_KENYA, Route31_EventScript_SleepyManKenya
	msgbox Route31_Text_SleepyMan
	release
	end

Route31_EventScript_SleepyManKenya::
	msgbox Route31_Text_SleepyManGotMail
	special TakeKenya
	goto_if_eq VAR_RESULT, 0, Route31_EventScript_SleepyManNoKenya
	goto_if_eq VAR_RESULT, 1, Route31_EventScript_SleepyManLastMon
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox Route31_Text_HandedOverKenya
	call EventScript_RestorePrevTextColor
	msgbox Route31_Text_ReadingMail
	setflag FLAG_GAVE_KENYA
Route31_EventScript_SleepyManGiveTM::
	checkitemspace ITEM_TM50
	goto_if_eq VAR_RESULT, FALSE, Route31_EventScript_SleepyManNoRoom
	giveitem_msg Route31_Text_ReceivedTM50, ITEM_TM50
	setflag FLAG_GOT_TM50_FROM_ROUTE31_MAN
Route31_EventScript_SleepyManDescribeTM::
	msgbox Route31_Text_DescribeTM50
	release
	end

Route31_EventScript_SleepyManNoKenya::
	msgbox Route31_Text_NoKenya
	release
	end

Route31_EventScript_SleepyManLastMon::
	msgbox Route31_Text_CantTakeLastMon
	release
	end

Route31_EventScript_SleepyManNoRoom::
	msgbox Route31_Text_SleepyManNoRoom
	release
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
