PokemonMansion_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, PokemonMansion_B1F_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, PokemonMansion_B1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, PokemonMansion_B1F_OnResume
	.byte 0

PokemonMansion_B1F_OnLoad::
	call_if_set FLAG_POKEMON_MANSION_SWITCH_STATE, PokemonMansion_EventScript_PressSwitch_B1F
	call_if_defeated TRAINER_LEADER_BLAINE_MASTERS, PokemonMansion_B1F_EventScript_ShowLastDiary
	end

@ Pokémon Reclamation (the project owner, 2026-12-23, #109): once BLAINE falls in the Masters League, a last page lies
@ on the lab's table and MEW floats among the plants. Only FLAG_CAUGHT_MEW ends it: after any other end of the battle
@ (knocked out, run from, lost to) it is back on the next visit. FLAG_TEMP_1 hides it.
PokemonMansion_B1F_EventScript_ShowLastDiary::
	setmetatile 6, 7, METATILE_PokemonMansion_TableWithDiary_Basement, 1
	return

PokemonMansion_B1F_OnTransition::
	call_if_not_defeated TRAINER_LEADER_BLAINE_MASTERS, PokemonMansion_B1F_EventScript_HideMew
	call_if_set FLAG_CAUGHT_MEW, PokemonMansion_B1F_EventScript_HideMew
	end

PokemonMansion_B1F_EventScript_HideMew::
	setflag FLAG_TEMP_1
	return

PokemonMansion_B1F_OnResume::
	call_if_set FLAG_SYS_SPECIAL_WILD_BATTLE, PokemonMansion_B1F_EventScript_TryRemoveMew
	end

PokemonMansion_B1F_EventScript_TryRemoveMew::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, EventScript_Return
	removeobject VAR_LAST_TALKED
	return

PokemonMansion_B1F_EventScript_LastDiary::
	goto_if_not_defeated TRAINER_LEADER_BLAINE_MASTERS, EventScript_ReleaseEnd
	msgbox PokemonMansion_B1F_Text_LastDiary, MSGBOX_SIGN
	end

PokemonMansion_B1F_EventScript_Mew::
	goto_if_questlog EventScript_ReleaseEnd
	special QuestLog_CutRecording
	lock
	faceplayer
	waitse
	playmoncry SPECIES_MEW, CRY_MODE_ENCOUNTER
	message PokemonMansion_B1F_Text_Mew
	waitmessage
	waitmoncry
	delay 20
	playbgm MUS_ENCOUNTER_GYM_LEADER, 0
	waitbuttonpress
	seteventmon SPECIES_MEW, 70
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	special StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, PokemonMansion_B1F_EventScript_CaughtMew
	setvar VAR_0x8004, SPECIES_MEW
	goto EventScript_MonFlewAway
	end

PokemonMansion_B1F_EventScript_CaughtMew::
	setflag FLAG_CAUGHT_MEW
	release
	end

PokemonMansion_B1F_EventScript_Statue::
	lockall
	setvar VAR_0x8004, 3
	call PokemonMansion_EventScript_SecretSwitch
	playse SE_UNLOCK
	special DrawWholeMapView
	waitse
	releaseall
	end

PokemonMansion_B1F_EventScript_DiarySep1st::
	msgbox PokemonMansion_B1F_Text_MewtwoIsFarTooPowerful, MSGBOX_SIGN
	end

PokemonMansion_B1F_EventScript_Lewis::
	trainerbattle_single TRAINER_BURGLAR_LEWIS, PokemonMansion_B1F_Text_LewisIntro, PokemonMansion_B1F_Text_LewisDefeat
	msgbox PokemonMansion_B1F_Text_LewisPostBattle, MSGBOX_AUTOCLOSE
	end

PokemonMansion_B1F_EventScript_Ivan::
	trainerbattle_single TRAINER_SCIENTIST_IVAN, PokemonMansion_B1F_Text_IvanIntro, PokemonMansion_B1F_Text_IvanDefeat
	msgbox PokemonMansion_B1F_Text_IvanPostBattle, MSGBOX_AUTOCLOSE
	end
