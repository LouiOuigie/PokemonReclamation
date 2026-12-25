Route45_MapScripts::
	.byte 0

@ Crystal's trainers at Crystal's +20, evolved where the level allows (ADR 0004). PARRY, Crystal's phone rematch, is a VS Seeker
@ rematch here. QUENTIN is talked to: Crystal gives him no line of sight.
Route45_EventScript_Erik::
	trainerbattle_single TRAINER_HIKER_ERIK, Route45_Text_ErikIntro, Route45_Text_ErikDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_ErikRematch
	msgbox Route45_Text_ErikPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_ErikRematch::
	trainerbattle_rematch TRAINER_HIKER_ERIK, Route45_Text_ErikIntro, Route45_Text_ErikDefeat
	msgbox Route45_Text_ErikPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Michael::
	trainerbattle_single TRAINER_HIKER_MICHAEL, Route45_Text_MichaelIntro, Route45_Text_MichaelDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_MichaelRematch
	msgbox Route45_Text_MichaelPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_MichaelRematch::
	trainerbattle_rematch TRAINER_HIKER_MICHAEL, Route45_Text_MichaelIntro, Route45_Text_MichaelDefeat
	msgbox Route45_Text_MichaelPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Parry::
	trainerbattle_single TRAINER_HIKER_PARRY, Route45_Text_ParryIntro, Route45_Text_ParryDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_ParryRematch
	msgbox Route45_Text_ParryPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_ParryRematch::
	trainerbattle_rematch TRAINER_HIKER_PARRY, Route45_Text_ParryIntro, Route45_Text_ParryDefeat
	msgbox Route45_Text_ParryPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Timothy::
	trainerbattle_single TRAINER_HIKER_TIMOTHY, Route45_Text_TimothyIntro, Route45_Text_TimothyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_TimothyRematch
	msgbox Route45_Text_TimothyPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_TimothyRematch::
	trainerbattle_rematch TRAINER_HIKER_TIMOTHY, Route45_Text_TimothyIntro, Route45_Text_TimothyDefeat
	msgbox Route45_Text_TimothyPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Kenji::
	trainerbattle_single TRAINER_BLACK_BELT_KENJI, Route45_Text_KenjiIntro, Route45_Text_KenjiDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_KenjiRematch
	msgbox Route45_Text_KenjiPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_KenjiRematch::
	trainerbattle_rematch TRAINER_BLACK_BELT_KENJI, Route45_Text_KenjiIntro, Route45_Text_KenjiDefeat
	msgbox Route45_Text_KenjiPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Ryan::
	trainerbattle_single TRAINER_COOLTRAINER_RYAN, Route45_Text_RyanIntro, Route45_Text_RyanDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_RyanRematch
	msgbox Route45_Text_RyanPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_RyanRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_RYAN, Route45_Text_RyanIntro, Route45_Text_RyanDefeat
	msgbox Route45_Text_RyanPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Kelly::
	trainerbattle_single TRAINER_COOLTRAINER_KELLY, Route45_Text_KellyIntro, Route45_Text_KellyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_KellyRematch
	msgbox Route45_Text_KellyPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_KellyRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_KELLY, Route45_Text_KellyIntro, Route45_Text_KellyDefeat
	msgbox Route45_Text_KellyPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Quentin::
	trainerbattle_single TRAINER_CAMPER_QUENTIN, Route45_Text_QuentinIntro, Route45_Text_QuentinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route45_EventScript_QuentinRematch
	msgbox Route45_Text_QuentinPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_QuentinRematch::
	trainerbattle_rematch TRAINER_CAMPER_QUENTIN, Route45_Text_QuentinIntro, Route45_Text_QuentinDefeat
	msgbox Route45_Text_QuentinPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Sign::
	msgbox Route45_Text_Sign, MSGBOX_SIGN
	end
