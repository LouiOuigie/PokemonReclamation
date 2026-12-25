Route26_MapScripts::
	.byte 0

@ Crystal's trainers at Crystal's +19, evolved where the level allows (ADR 0004). GAVEN and BETH,
@ Crystal's phone rematches, are VS Seeker rematches here.
Route26_EventScript_Jake::
	trainerbattle_single TRAINER_COOLTRAINER_JAKE, Route26_Text_JakeIntro, Route26_Text_JakeDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route26_EventScript_JakeRematch
	msgbox Route26_Text_JakePostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_JakeRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_JAKE, Route26_Text_JakeIntro, Route26_Text_JakeDefeat
	msgbox Route26_Text_JakePostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_Gaven::
	trainerbattle_single TRAINER_COOLTRAINER_GAVEN, Route26_Text_GavenIntro, Route26_Text_GavenDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route26_EventScript_GavenRematch
	msgbox Route26_Text_GavenPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_GavenRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_GAVEN, Route26_Text_GavenIntro, Route26_Text_GavenDefeat
	msgbox Route26_Text_GavenPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_Joyce::
	trainerbattle_single TRAINER_COOLTRAINER_JOYCE, Route26_Text_JoyceIntro, Route26_Text_JoyceDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route26_EventScript_JoyceRematch
	msgbox Route26_Text_JoycePostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_JoyceRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_JOYCE, Route26_Text_JoyceIntro, Route26_Text_JoyceDefeat
	msgbox Route26_Text_JoycePostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_Beth::
	trainerbattle_single TRAINER_COOLTRAINER_BETH, Route26_Text_BethIntro, Route26_Text_BethDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route26_EventScript_BethRematch
	msgbox Route26_Text_BethPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_BethRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_BETH, Route26_Text_BethIntro, Route26_Text_BethDefeat
	msgbox Route26_Text_BethPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_Richard::
	trainerbattle_single TRAINER_PSYCHIC_RICHARD, Route26_Text_RichardIntro, Route26_Text_RichardDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route26_EventScript_RichardRematch
	msgbox Route26_Text_RichardPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_RichardRematch::
	trainerbattle_rematch TRAINER_PSYCHIC_RICHARD, Route26_Text_RichardIntro, Route26_Text_RichardDefeat
	msgbox Route26_Text_RichardPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_Scott::
	trainerbattle_single TRAINER_FISHERMAN_SCOTT, Route26_Text_ScottIntro, Route26_Text_ScottDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route26_EventScript_ScottRematch
	msgbox Route26_Text_ScottPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_ScottRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_SCOTT, Route26_Text_ScottIntro, Route26_Text_ScottDefeat
	msgbox Route26_Text_ScottPostBattle, MSGBOX_AUTOCLOSE
	end

Route26_EventScript_Sign::
	msgbox Route26_Text_Sign, MSGBOX_SIGN
	end
