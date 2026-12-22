Route39_MapScripts::
	.byte 0

Route39_EventScript_Eugene::
	trainerbattle_single TRAINER_SAILOR_EUGENE, Route39_Text_EugeneIntro, Route39_Text_EugeneDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route39_EventScript_EugeneRematch
	msgbox Route39_Text_EugenePostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_EugeneRematch::
	trainerbattle_rematch TRAINER_SAILOR_EUGENE, Route39_Text_EugeneIntro, Route39_Text_EugeneDefeat
	msgbox Route39_Text_EugenePostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_Derek::
	trainerbattle_single TRAINER_POKEFAN_DEREK, Route39_Text_DerekIntro, Route39_Text_DerekDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route39_EventScript_DerekRematch
	msgbox Route39_Text_DerekPostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_DerekRematch::
	trainerbattle_rematch TRAINER_POKEFAN_DEREK, Route39_Text_DerekIntro, Route39_Text_DerekDefeat
	msgbox Route39_Text_DerekPostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_Ruth::
	trainerbattle_single TRAINER_POKEFAN_RUTH, Route39_Text_RuthIntro, Route39_Text_RuthDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route39_EventScript_RuthRematch
	msgbox Route39_Text_RuthPostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_RuthRematch::
	trainerbattle_rematch TRAINER_POKEFAN_RUTH, Route39_Text_RuthIntro, Route39_Text_RuthDefeat
	msgbox Route39_Text_RuthPostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_Norman::
	trainerbattle_single TRAINER_PSYCHIC_NORMAN, Route39_Text_NormanIntro, Route39_Text_NormanDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route39_EventScript_NormanRematch
	msgbox Route39_Text_NormanPostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_NormanRematch::
	trainerbattle_rematch TRAINER_PSYCHIC_NORMAN, Route39_Text_NormanIntro, Route39_Text_NormanDefeat
	msgbox Route39_Text_NormanPostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_Jaime::
	trainerbattle_single TRAINER_POKEFAN_JAIME, Route39_Text_JaimeIntro, Route39_Text_JaimeDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route39_EventScript_JaimeRematch
	msgbox Route39_Text_JaimePostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_JaimeRematch::
	trainerbattle_rematch TRAINER_POKEFAN_JAIME, Route39_Text_JaimeIntro, Route39_Text_JaimeDefeat
	msgbox Route39_Text_JaimePostBattle, MSGBOX_AUTOCLOSE
	end

Route39_EventScript_Miltank::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_MILTANK, CRY_MODE_NORMAL
	msgbox Route39_Text_Miltank
	waitmoncry
	release
	end

Route39_EventScript_RouteSign::
	msgbox Route39_Text_RouteSign, MSGBOX_SIGN
	end

Route39_EventScript_FarmSign::
	msgbox Route39_Text_FarmSign, MSGBOX_SIGN
	end

Route39_EventScript_TrainerTips::
	msgbox Route39_Text_TrainerTips, MSGBOX_SIGN
	end
