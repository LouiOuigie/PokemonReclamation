@ Pokémon Reclamation: Mt. Mortar's upper floor, above the waterfall (part 2, docs/mt-mortar-plan.md).
MtMortar_2F_MapScripts::
	.byte 0

@ Crystal's HUGH, MARKUS's lost partner: MARKUS (1F) asks after his SEADRA that knows WATERFALL.
MtMortar_2F_EventScript_Hugh::
	trainerbattle_single TRAINER_SUPER_NERD_HUGH, MtMortar_2F_Text_HughIntro, MtMortar_2F_Text_HughDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_2F_EventScript_HughRematch
	msgbox MtMortar_2F_Text_HughPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_2F_EventScript_HughRematch::
	trainerbattle_rematch TRAINER_SUPER_NERD_HUGH, MtMortar_2F_Text_HughIntro, MtMortar_2F_Text_HughDefeat
	msgbox MtMortar_2F_Text_HughPostBattle, MSGBOX_AUTOCLOSE
	end
