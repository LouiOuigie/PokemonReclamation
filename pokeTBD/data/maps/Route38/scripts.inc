Route38_MapScripts::
	.byte 0

Route38_EventScript_Chad::
	trainerbattle_single TRAINER_SCHOOL_KID_CHAD, Route38_Text_ChadIntro, Route38_Text_ChadDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route38_EventScript_ChadRematch
	msgbox Route38_Text_ChadPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_ChadRematch::
	trainerbattle_rematch TRAINER_SCHOOL_KID_CHAD, Route38_Text_ChadIntro, Route38_Text_ChadDefeat
	msgbox Route38_Text_ChadPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_Dana::
	trainerbattle_single TRAINER_LASS_DANA, Route38_Text_DanaIntro, Route38_Text_DanaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route38_EventScript_DanaRematch
	msgbox Route38_Text_DanaPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_DanaRematch::
	trainerbattle_rematch TRAINER_LASS_DANA, Route38_Text_DanaIntro, Route38_Text_DanaDefeat
	msgbox Route38_Text_DanaPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_Toby::
	trainerbattle_single TRAINER_BIRD_KEEPER_TOBY, Route38_Text_TobyIntro, Route38_Text_TobyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route38_EventScript_TobyRematch
	msgbox Route38_Text_TobyPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_TobyRematch::
	trainerbattle_rematch TRAINER_BIRD_KEEPER_TOBY, Route38_Text_TobyIntro, Route38_Text_TobyDefeat
	msgbox Route38_Text_TobyPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_Valerie::
	trainerbattle_single TRAINER_BEAUTY_VALERIE, Route38_Text_ValerieIntro, Route38_Text_ValerieDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route38_EventScript_ValerieRematch
	msgbox Route38_Text_ValeriePostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_ValerieRematch::
	trainerbattle_rematch TRAINER_BEAUTY_VALERIE, Route38_Text_ValerieIntro, Route38_Text_ValerieDefeat
	msgbox Route38_Text_ValeriePostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_Harry::
	trainerbattle_single TRAINER_SAILOR_HARRY, Route38_Text_HarryIntro, Route38_Text_HarryDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route38_EventScript_HarryRematch
	msgbox Route38_Text_HarryPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_HarryRematch::
	trainerbattle_rematch TRAINER_SAILOR_HARRY, Route38_Text_HarryIntro, Route38_Text_HarryDefeat
	msgbox Route38_Text_HarryPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_Olivia::
	trainerbattle_single TRAINER_BEAUTY_OLIVIA_ROUTE38, Route38_Text_OliviaIntro, Route38_Text_OliviaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route38_EventScript_OliviaRematch
	msgbox Route38_Text_OliviaPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_OliviaRematch::
	trainerbattle_rematch TRAINER_BEAUTY_OLIVIA_ROUTE38, Route38_Text_OliviaIntro, Route38_Text_OliviaDefeat
	msgbox Route38_Text_OliviaPostBattle, MSGBOX_AUTOCLOSE
	end

Route38_EventScript_RouteSign::
	msgbox Route38_Text_RouteSign, MSGBOX_SIGN
	end

Route38_EventScript_TrainerTips::
	msgbox Route38_Text_TrainerTips, MSGBOX_SIGN
	end
