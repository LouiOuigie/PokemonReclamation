@ Pokémon Reclamation: the Johto League (ADR 0009). The four rooms share FireRed's League state: the
@ FLAG_DEFEATED_* flags (this room's is FLAG_DEFEATED_LANCE) and VAR_MAP_SCENE_POKEMON_LEAGUE,
@ which a whiteout or the Hall of Fame resets for either League.
JohtoLeague_KarensRoom_MapScripts::
	map_script MAP_SCRIPT_ON_RESUME, JohtoLeague_KarensRoom_OnResume
	map_script MAP_SCRIPT_ON_LOAD, JohtoLeague_KarensRoom_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, JohtoLeague_KarensRoom_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, JohtoLeague_KarensRoom_OnFrame
	.byte 0

JohtoLeague_KarensRoom_OnResume::
	setvar VAR_0x8004, 3
	call PokemonLeague_EventScript_DoLightingEffect
	end

JohtoLeague_KarensRoom_OnLoad::
	call_if_set FLAG_DEFEATED_LANCE, PokemonLeague_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, 4, JohtoLeague_EventScript_CloseEntry
	end

JohtoLeague_KarensRoom_OnWarp::
	map_script_2 VAR_TEMP_1, 0, JohtoLeague_KarensRoom_EventScript_TurnPlayerNorth
	.2byte 0

JohtoLeague_KarensRoom_EventScript_TurnPlayerNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

JohtoLeague_KarensRoom_OnFrame::
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 3, JohtoLeague_KarensRoom_EventScript_EnterRoom
	.2byte 0

JohtoLeague_KarensRoom_EventScript_EnterRoom::
	lockall
	call JohtoLeague_EventScript_EnterRoom
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 4
	releaseall
	end

JohtoLeague_KarensRoom_EventScript_Karen::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LANCE, JohtoLeague_KarensRoom_EventScript_PostBattle
	msgbox JohtoLeague_KarensRoom_Text_Intro
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_5
	@ the rematch team (63 to 73) once the Reclamation is won: until then the first team, however often
	call_if_set FLAG_LOCKOUT_ACTIVE, JohtoLeague_KarensRoom_EventScript_Battle
	call_if_unset FLAG_LOCKOUT_ACTIVE, JohtoLeague_KarensRoom_EventScript_Rematch
	clearflag FLAG_TEMP_5
	setflag FLAG_DEFEATED_LANCE
	call PokemonLeague_EventScript_OpenDoor
	call JohtoLeague_KarensRoom_EventScript_SaysGoOn
	release
	end

JohtoLeague_KarensRoom_EventScript_PostBattle::
	call JohtoLeague_KarensRoom_EventScript_SaysGoOn
	release
	end

JohtoLeague_KarensRoom_EventScript_SaysGoOn::
	goto_if_ge VAR_MASTERS_LEAGUE, 4, JohtoLeague_KarensRoom_EventScript_NoChampion
	msgbox JohtoLeague_KarensRoom_Text_PostBattle
	return

@ SILVER is on MT. SILVER
JohtoLeague_KarensRoom_EventScript_NoChampion::
	msgbox JohtoLeague_KarensRoom_Text_NoChampion
	return

JohtoLeague_KarensRoom_EventScript_Battle::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_KAREN, JohtoLeague_KarensRoom_Text_Defeat
	return

JohtoLeague_KarensRoom_EventScript_Rematch::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_KAREN_REMATCH, JohtoLeague_KarensRoom_Text_Defeat
	return
