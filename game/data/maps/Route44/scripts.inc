Route44_MapScripts::
	.byte 0

Route44_EventScript_Vance::
	trainerbattle_single TRAINER_BIRD_KEEPER_VANCE, Route44_Text_VanceIntro, Route44_Text_VanceDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route44_EventScript_VanceRematch
	msgbox Route44_Text_VancePostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_VanceRematch::
	trainerbattle_rematch TRAINER_BIRD_KEEPER_VANCE, Route44_Text_VanceIntro, Route44_Text_VanceDefeat
	msgbox Route44_Text_VancePostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_Phil::
	trainerbattle_single TRAINER_PSYCHIC_PHIL, Route44_Text_PhilIntro, Route44_Text_PhilDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route44_EventScript_PhilRematch
	msgbox Route44_Text_PhilPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_PhilRematch::
	trainerbattle_rematch TRAINER_PSYCHIC_PHIL, Route44_Text_PhilIntro, Route44_Text_PhilDefeat
	msgbox Route44_Text_PhilPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_Wilton::
	trainerbattle_single TRAINER_FISHERMAN_WILTON, Route44_Text_WiltonIntro, Route44_Text_WiltonDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route44_EventScript_WiltonRematch
	msgbox Route44_Text_WiltonPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_WiltonRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_WILTON, Route44_Text_WiltonIntro, Route44_Text_WiltonDefeat
	msgbox Route44_Text_WiltonPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_Edgar::
	trainerbattle_single TRAINER_FISHERMAN_EDGAR, Route44_Text_EdgarIntro, Route44_Text_EdgarDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route44_EventScript_EdgarRematch
	msgbox Route44_Text_EdgarPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_EdgarRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_EDGAR, Route44_Text_EdgarIntro, Route44_Text_EdgarDefeat
	msgbox Route44_Text_EdgarPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_Cybil::
	trainerbattle_single TRAINER_COOLTRAINER_CYBIL, Route44_Text_CybilIntro, Route44_Text_CybilDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route44_EventScript_CybilRematch
	msgbox Route44_Text_CybilPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_CybilRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_CYBIL, Route44_Text_CybilIntro, Route44_Text_CybilDefeat
	msgbox Route44_Text_CybilPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_Zach::
	trainerbattle_single TRAINER_POKEMANIAC_ZACH, Route44_Text_ZachIntro, Route44_Text_ZachDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route44_EventScript_ZachRematch
	msgbox Route44_Text_ZachPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_ZachRematch::
	trainerbattle_rematch TRAINER_POKEMANIAC_ZACH, Route44_Text_ZachIntro, Route44_Text_ZachDefeat
	msgbox Route44_Text_ZachPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_Allen::
	trainerbattle_single TRAINER_COOLTRAINER_ALLEN, Route44_Text_AllenIntro, Route44_Text_AllenDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route44_EventScript_AllenRematch
	msgbox Route44_Text_AllenPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_AllenRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_ALLEN, Route44_Text_AllenIntro, Route44_Text_AllenDefeat
	msgbox Route44_Text_AllenPostBattle, MSGBOX_AUTOCLOSE
	end

Route44_EventScript_IcePathSign::
	msgbox Route44_Text_IcePathSign, MSGBOX_SIGN
	end

Route44_EventScript_Sign::
	msgbox Route44_Text_Sign, MSGBOX_SIGN
	end
