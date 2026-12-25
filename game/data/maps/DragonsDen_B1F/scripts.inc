DragonsDen_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, DragonsDen_B1F_OnTransition
	.byte 0

@ Crystal's trainers at Crystal's +15; Crystal's two LEA & PIA trainers are one double battle, as
@ FireRed's twins are. Clair's TM scene is left out (she gives TM02 at the Gym).
@ Silver trains here once the RISINGBADGE is won (Crystal: Tuesdays and Thursdays until he is beaten
@ at Mt. Moon; here every day, like the weekday siblings). He doesn't battle. FLAG_TEMP_1 hides him,
@ FLAG_TEMP_2 marks that he has spoken on this visit.
DragonsDen_B1F_OnTransition::
	call_if_lt VAR_MASTERS_LEAGUE, 2, DragonsDen_B1F_EventScript_HideDrake
	call_if_lt VAR_MASTERS_LEAGUE, 2, DragonsDen_B1F_EventScript_HideLance
	call_if_defeated TRAINER_ELITE_FOUR_LANCE_MASTERS, DragonsDen_B1F_EventScript_HideLance
	call DragonsDen_B1F_EventScript_CheckLance
	call_if_unset FLAG_JOHTO_BADGE08_GET, DragonsDen_B1F_EventScript_HideSilver
	end

DragonsDen_B1F_EventScript_HideSilver::
	setflag FLAG_TEMP_1
	return

DragonsDen_B1F_EventScript_Silver::
	lock
	faceplayer
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	goto_if_set FLAG_TEMP_2, DragonsDen_B1F_EventScript_SilverAgain
	msgbox DragonsDen_B1F_Text_SilverTraining1
	setflag FLAG_TEMP_2
	fadedefaultbgm
	release
	end

DragonsDen_B1F_EventScript_SilverAgain::
	msgbox DragonsDen_B1F_Text_SilverTraining2
	fadedefaultbgm
	release
	end
DragonsDen_B1F_EventScript_Darin::
	trainerbattle_single TRAINER_COOLTRAINER_DARIN, DragonsDen_B1F_Text_DarinSeen, DragonsDen_B1F_Text_DarinBeaten
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, DragonsDen_B1F_EventScript_DarinRematch
	msgbox DragonsDen_B1F_Text_DarinAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_DarinRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_DARIN, DragonsDen_B1F_Text_DarinSeen, DragonsDen_B1F_Text_DarinBeaten
	msgbox DragonsDen_B1F_Text_DarinAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_Cara::
	trainerbattle_single TRAINER_COOLTRAINER_CARA, DragonsDen_B1F_Text_CaraSeen, DragonsDen_B1F_Text_CaraBeaten
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, DragonsDen_B1F_EventScript_CaraRematch
	msgbox DragonsDen_B1F_Text_CaraAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_CaraRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_CARA, DragonsDen_B1F_Text_CaraSeen, DragonsDen_B1F_Text_CaraBeaten
	msgbox DragonsDen_B1F_Text_CaraAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_Lea::
	trainerbattle_double TRAINER_TWINS_LEA_AND_PIA, DragonsDen_B1F_Text_LeaSeen, DragonsDen_B1F_Text_LeaBeaten, DragonsDen_B1F_Text_LeaNotEnoughMons
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, DragonsDen_B1F_EventScript_LeaRematch
	msgbox DragonsDen_B1F_Text_LeaAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_LeaRematch::
	trainerbattle_rematch_double TRAINER_TWINS_LEA_AND_PIA, DragonsDen_B1F_Text_LeaSeen, DragonsDen_B1F_Text_LeaBeaten, DragonsDen_B1F_Text_LeaNotEnoughMons
	msgbox DragonsDen_B1F_Text_LeaAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_Pia::
	trainerbattle_double TRAINER_TWINS_LEA_AND_PIA, DragonsDen_B1F_Text_PiaSeen, DragonsDen_B1F_Text_PiaBeaten, DragonsDen_B1F_Text_PiaNotEnoughMons
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, DragonsDen_B1F_EventScript_PiaRematch
	msgbox DragonsDen_B1F_Text_PiaAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_PiaRematch::
	trainerbattle_rematch_double TRAINER_TWINS_LEA_AND_PIA, DragonsDen_B1F_Text_PiaSeen, DragonsDen_B1F_Text_PiaBeaten, DragonsDen_B1F_Text_PiaNotEnoughMons
	msgbox DragonsDen_B1F_Text_PiaAfter, MSGBOX_AUTOCLOSE
	end

DragonsDen_B1F_EventScript_ShrineSign::
	msgbox DragonsDen_B1F_Text_ShrineSign, MSGBOX_SIGN
	end

@ Pokémon Reclamation, the Masters League: once the eight Leaders are beaten and until he is, LANCE trains here.
DragonsDen_B1F_EventScript_CheckLance::
	specialvar VAR_RESULT, CountBeatenMastersLeaders
	goto_if_lt VAR_RESULT, 8, DragonsDen_B1F_EventScript_HideLance
	return

DragonsDen_B1F_EventScript_HideLance::
	setflag FLAG_TEMP_3
	return

DragonsDen_B1F_EventScript_Lance::
	lock
	faceplayer
	msgbox DragonsDen_B1F_Text_LanceHere
	closemessage
	playmoncry SPECIES_RAYQUAZA, CRY_MODE_ENCOUNTER
	waitmoncry
	msgbox DragonsDen_B1F_Text_LanceReady
	release
	end

@ Pokémon Reclamation, the Masters League: DRAKE, from HOENN (the project owner, 2026-12-24). The player may take the
@ battle or leave it, as often as they like.
DragonsDen_B1F_EventScript_HideDrake::
	setflag FLAG_TEMP_4
	return

DragonsDen_B1F_EventScript_Drake::
	lock
	faceplayer
	goto_if_defeated TRAINER_ELITE_FOUR_DRAKE_MASTERS, DragonsDen_B1F_EventScript_DrakeAgain
	msgbox DragonsDen_B1F_Text_DrakeChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, DragonsDen_B1F_EventScript_DrakeDeclined
	goto DragonsDen_B1F_EventScript_DrakeBattle

DragonsDen_B1F_EventScript_DrakeAgain::
	goto_if_unset FLAG_GOT_TRAPINCH_FROM_DRAKE, DragonsDen_B1F_EventScript_DrakePrize
	msgbox DragonsDen_B1F_Text_DrakeAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, DragonsDen_B1F_EventScript_DrakeNotAgain
DragonsDen_B1F_EventScript_DrakeBattle::
	msgbox DragonsDen_B1F_Text_DrakeAccepted
	trainerbattle_no_intro TRAINER_ELITE_FOUR_DRAKE_MASTERS, DragonsDen_B1F_Text_DrakeDefeat
	textcolor NPC_TEXT_COLOR_MALE
	msgbox DragonsDen_B1F_Text_DrakeAfter
	goto_if_set FLAG_GOT_TRAPINCH_FROM_DRAKE, DragonsDen_B1F_EventScript_DrakeNotAgain
@ Once, when beaten; later, to a player who had no room for it, or who beat DRAKE before there was a prize.
DragonsDen_B1F_EventScript_DrakePrize::
	msgbox DragonsDen_B1F_Text_DrakePrize
	setvar VAR_TEMP_1, SPECIES_TRAPINCH
	call MastersLeague_EventScript_GivePrizeMon
	goto_if_eq VAR_TEMP_2, FALSE, DragonsDen_B1F_EventScript_DrakeNotAgain
	setflag FLAG_GOT_TRAPINCH_FROM_DRAKE
DragonsDen_B1F_EventScript_DrakeNotAgain::
	goto MastersLeague_EventScript_HoennWhoIsNext

DragonsDen_B1F_EventScript_DrakeDeclined::
	msgbox DragonsDen_B1F_Text_DrakeDeclined
	release
	end
