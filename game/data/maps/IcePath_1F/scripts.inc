IcePath_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IcePath_1F_OnTransition
	.byte 0

@ B2F's four boulders are hidden until their twins on B1F fall through the holes (FireRed's
@ mechanism clears the flag): hide them once, the first time the player comes in.
IcePath_1F_OnTransition::
	call_if_lt VAR_MASTERS_LEAGUE, 2, IcePath_1F_EventScript_HideGlacia
	goto_if_set FLAG_ICE_PATH_BOULDERS_READY, IcePath_1F_EventScript_End
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_1
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_2
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_3
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_4
	setflag FLAG_ICE_PATH_BOULDERS_READY
IcePath_1F_EventScript_End::
	end

@ Pokémon Reclamation, the Masters League: GLACIA, from HOENN (the project owner, 2026-12-24). The player may take the
@ battle or leave it, as often as they like.
IcePath_1F_EventScript_HideGlacia::
	setflag FLAG_TEMP_1
	return

IcePath_1F_EventScript_Glacia::
	lock
	faceplayer
	goto_if_defeated TRAINER_ELITE_FOUR_GLACIA_MASTERS, IcePath_1F_EventScript_GlaciaAgain
	msgbox IcePath_1F_Text_GlaciaChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IcePath_1F_EventScript_GlaciaDeclined
	goto IcePath_1F_EventScript_GlaciaBattle

IcePath_1F_EventScript_GlaciaAgain::
	goto_if_unset FLAG_GOT_SPHEAL_FROM_GLACIA, IcePath_1F_EventScript_GlaciaPrize
	msgbox IcePath_1F_Text_GlaciaAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IcePath_1F_EventScript_GlaciaNotAgain
IcePath_1F_EventScript_GlaciaBattle::
	msgbox IcePath_1F_Text_GlaciaAccepted
	trainerbattle_no_intro TRAINER_ELITE_FOUR_GLACIA_MASTERS, IcePath_1F_Text_GlaciaDefeat
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox IcePath_1F_Text_GlaciaAfter
	goto_if_set FLAG_GOT_SPHEAL_FROM_GLACIA, IcePath_1F_EventScript_GlaciaNotAgain
@ Once, when beaten; later, to a player who had no room for it, or who beat GLACIA before there was a prize.
IcePath_1F_EventScript_GlaciaPrize::
	msgbox IcePath_1F_Text_GlaciaPrize
	setvar VAR_TEMP_1, SPECIES_SPHEAL
	call MastersLeague_EventScript_GivePrizeMon
	goto_if_eq VAR_TEMP_2, FALSE, IcePath_1F_EventScript_GlaciaNotAgain
	setflag FLAG_GOT_SPHEAL_FROM_GLACIA
IcePath_1F_EventScript_GlaciaNotAgain::
	goto MastersLeague_EventScript_HoennWhoIsNext

IcePath_1F_EventScript_GlaciaDeclined::
	msgbox IcePath_1F_Text_GlaciaDeclined
	release
	end
