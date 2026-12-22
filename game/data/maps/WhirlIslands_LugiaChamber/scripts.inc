WhirlIslands_LugiaChamber_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, WhirlIslands_LugiaChamber_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, WhirlIslands_LugiaChamber_OnResume
	.byte 0

@ As in Crystal, Lugia shows itself only to a player carrying the SILVER WING (the Radio Tower's
@ DIRECTOR gives it, as in Pokemon Silver), and never again once caught or beaten.
WhirlIslands_LugiaChamber_OnTransition::
	call_if_set FLAG_HIDE_WHIRL_ISLANDS_LUGIA, WhirlIslands_LugiaChamber_EventScript_HideLugia
	checkitem ITEM_SILVER_WING
	call_if_eq VAR_RESULT, FALSE, WhirlIslands_LugiaChamber_EventScript_HideLugia
	end

WhirlIslands_LugiaChamber_EventScript_HideLugia::
	setflag FLAG_TEMP_2
	return

WhirlIslands_LugiaChamber_OnResume::
	call_if_set FLAG_SYS_SPECIAL_WILD_BATTLE, WhirlIslands_LugiaChamber_EventScript_TryRemoveLugia
	end

WhirlIslands_LugiaChamber_EventScript_TryRemoveLugia::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, EventScript_Return
	removeobject LOCALID_WHIRL_ISLANDS_LUGIA
	return

@ Pokémon Reclamation (the project owner, 2026-12-06): Lugia waits in its pool, level 50, catchable. Beaten, it flies away for good; run from, it stays (as FireRed's legendaries).
WhirlIslands_LugiaChamber_EventScript_Lugia::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_LUGIA, CRY_MODE_ENCOUNTER
	message WhirlIslands_LugiaChamber_Text_Lugia
	waitmessage
	waitmoncry
	waitbuttonpress
	closemessage
	seteventmon SPECIES_LUGIA, 50
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	special StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, WhirlIslands_LugiaChamber_EventScript_LugiaFlewAway
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, WhirlIslands_LugiaChamber_EventScript_LugiaStays
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, WhirlIslands_LugiaChamber_EventScript_LugiaStays
	setflag FLAG_HIDE_WHIRL_ISLANDS_LUGIA
	release
	end

WhirlIslands_LugiaChamber_EventScript_LugiaFlewAway::
	setflag FLAG_HIDE_WHIRL_ISLANDS_LUGIA
	setvar VAR_0x8004, SPECIES_LUGIA
	goto EventScript_MonFlewAway
	end

WhirlIslands_LugiaChamber_EventScript_LugiaStays::
	release
	end
