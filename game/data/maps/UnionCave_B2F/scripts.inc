UnionCave_B2F_MapScripts::
	.byte 0

UnionCave_B2F_EventScript_Nick::
	trainerbattle_single TRAINER_COOLTRAINER_NICK, UnionCave_B2F_Text_NickIntro, UnionCave_B2F_Text_NickDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, UnionCave_B2F_EventScript_NickRematch
	msgbox UnionCave_B2F_Text_NickPostBattle, MSGBOX_AUTOCLOSE
	end

UnionCave_B2F_EventScript_NickRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_NICK, UnionCave_B2F_Text_NickIntro, UnionCave_B2F_Text_NickDefeat
	msgbox UnionCave_B2F_Text_NickPostBattle, MSGBOX_AUTOCLOSE
	end

UnionCave_B2F_EventScript_Gwen::
	trainerbattle_single TRAINER_COOLTRAINER_GWEN, UnionCave_B2F_Text_GwenIntro, UnionCave_B2F_Text_GwenDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, UnionCave_B2F_EventScript_GwenRematch
	msgbox UnionCave_B2F_Text_GwenPostBattle, MSGBOX_AUTOCLOSE
	end

UnionCave_B2F_EventScript_GwenRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_GWEN, UnionCave_B2F_Text_GwenIntro, UnionCave_B2F_Text_GwenDefeat
	msgbox UnionCave_B2F_Text_GwenPostBattle, MSGBOX_AUTOCLOSE
	end

UnionCave_B2F_EventScript_Emma::
	trainerbattle_single TRAINER_COOLTRAINER_EMMA, UnionCave_B2F_Text_EmmaIntro, UnionCave_B2F_Text_EmmaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, UnionCave_B2F_EventScript_EmmaRematch
	msgbox UnionCave_B2F_Text_EmmaPostBattle, MSGBOX_AUTOCLOSE
	end

UnionCave_B2F_EventScript_EmmaRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_EMMA, UnionCave_B2F_Text_EmmaIntro, UnionCave_B2F_Text_EmmaDefeat
	msgbox UnionCave_B2F_Text_EmmaPostBattle, MSGBOX_AUTOCLOSE
	end

@ Pokémon Reclamation: Crystal's Friday Lapras, here a one-time encounter at the
@ steeper level curve (docs/adr/0004). It stays if the player runs away.
UnionCave_B2F_EventScript_Lapras::
	lock
	faceplayer
	setwildbattle SPECIES_LAPRAS, 28
	waitse
	playmoncry SPECIES_LAPRAS, CRY_MODE_ENCOUNTER
	message UnionCave_B2F_Text_Lapras
	waitmessage
	waitmoncry
	waitbuttonpress
	closemessage
	dowildbattle
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, UnionCave_B2F_EventScript_LaprasStays
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, UnionCave_B2F_EventScript_LaprasStays
	setflag FLAG_HIDE_UNION_CAVE_B2F_LAPRAS
	removeobject LOCALID_UNION_CAVE_B2F_LAPRAS
UnionCave_B2F_EventScript_LaprasStays::
	release
	end
