Route43_MapScripts::
	.byte 0

Route43_EventScript_Ben::
	trainerbattle_single TRAINER_POKEMANIAC_BEN, Route43_Text_BenIntro, Route43_Text_BenDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route43_EventScript_BenRematch
	msgbox Route43_Text_BenPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_BenRematch::
	trainerbattle_rematch TRAINER_POKEMANIAC_BEN, Route43_Text_BenIntro, Route43_Text_BenDefeat
	msgbox Route43_Text_BenPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_Brent::
	trainerbattle_single TRAINER_POKEMANIAC_BRENT, Route43_Text_BrentIntro, Route43_Text_BrentDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route43_EventScript_BrentRematch
	msgbox Route43_Text_BrentPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_BrentRematch::
	trainerbattle_rematch TRAINER_POKEMANIAC_BRENT, Route43_Text_BrentIntro, Route43_Text_BrentDefeat
	msgbox Route43_Text_BrentPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_Ron::
	trainerbattle_single TRAINER_POKEMANIAC_RON, Route43_Text_RonIntro, Route43_Text_RonDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route43_EventScript_RonRematch
	msgbox Route43_Text_RonPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_RonRematch::
	trainerbattle_rematch TRAINER_POKEMANIAC_RON, Route43_Text_RonIntro, Route43_Text_RonDefeat
	msgbox Route43_Text_RonPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_Marvin::
	trainerbattle_single TRAINER_FISHERMAN_MARVIN, Route43_Text_MarvinIntro, Route43_Text_MarvinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route43_EventScript_MarvinRematch
	msgbox Route43_Text_MarvinPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_MarvinRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_MARVIN, Route43_Text_MarvinIntro, Route43_Text_MarvinDefeat
	msgbox Route43_Text_MarvinPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_Tiffany::
	trainerbattle_single TRAINER_PICNICKER_TIFFANY, Route43_Text_TiffanyIntro, Route43_Text_TiffanyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route43_EventScript_TiffanyRematch
	msgbox Route43_Text_TiffanyPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_TiffanyRematch::
	trainerbattle_rematch TRAINER_PICNICKER_TIFFANY, Route43_Text_TiffanyIntro, Route43_Text_TiffanyDefeat
	msgbox Route43_Text_TiffanyPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_Spencer::
	trainerbattle_single TRAINER_CAMPER_SPENCER, Route43_Text_SpencerIntro, Route43_Text_SpencerDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route43_EventScript_SpencerRematch
	msgbox Route43_Text_SpencerPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_SpencerRematch::
	trainerbattle_rematch TRAINER_CAMPER_SPENCER, Route43_Text_SpencerIntro, Route43_Text_SpencerDefeat
	msgbox Route43_Text_SpencerPostBattle, MSGBOX_AUTOCLOSE
	end

Route43_EventScript_Sign1::
	msgbox Route43_Text_Sign1, MSGBOX_SIGN
	end

Route43_EventScript_Sign2::
	msgbox Route43_Text_Sign2, MSGBOX_SIGN
	end

Route43_EventScript_TrainerTips::
	msgbox Route43_Text_TrainerTips, MSGBOX_SIGN
	end
