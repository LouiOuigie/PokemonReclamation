@ Pokémon Reclamation: the Johto League (ADR 0009). The four rooms share FireRed's League state: the
@ FLAG_DEFEATED_* flags (this room's is FLAG_DEFEATED_BRUNO) and VAR_MAP_SCENE_POKEMON_LEAGUE,
@ which a whiteout or the Hall of Fame resets for either League.
JohtoLeague_DorisRoom_MapScripts::
	map_script MAP_SCRIPT_ON_RESUME, JohtoLeague_DorisRoom_OnResume
	map_script MAP_SCRIPT_ON_LOAD, JohtoLeague_DorisRoom_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, JohtoLeague_DorisRoom_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, JohtoLeague_DorisRoom_OnFrame
	.byte 0

JohtoLeague_DorisRoom_OnResume::
	setvar VAR_0x8004, 1
	call PokemonLeague_EventScript_DoLightingEffect
	end

JohtoLeague_DorisRoom_OnLoad::
	call_if_set FLAG_DEFEATED_BRUNO, PokemonLeague_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, 2, JohtoLeague_EventScript_CloseEntry
	end

JohtoLeague_DorisRoom_OnWarp::
	map_script_2 VAR_TEMP_1, 0, JohtoLeague_DorisRoom_EventScript_TurnPlayerNorth
	.2byte 0

JohtoLeague_DorisRoom_EventScript_TurnPlayerNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

JohtoLeague_DorisRoom_OnFrame::
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 1, JohtoLeague_DorisRoom_EventScript_EnterRoom
	.2byte 0

JohtoLeague_DorisRoom_EventScript_EnterRoom::
	lockall
	call JohtoLeague_EventScript_EnterRoom
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 2
	releaseall
	end

JohtoLeague_DorisRoom_EventScript_Dori::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_BRUNO, JohtoLeague_DorisRoom_EventScript_PostBattle
	msgbox JohtoLeague_DorisRoom_Text_Intro
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_5
	@ the rematch team (63 to 73) once the Reclamation is won: until then the first team, however often
	call_if_set FLAG_LOCKOUT_ACTIVE, JohtoLeague_DorisRoom_EventScript_Battle
	call_if_unset FLAG_LOCKOUT_ACTIVE, JohtoLeague_DorisRoom_EventScript_Rematch
	clearflag FLAG_TEMP_5
	setflag FLAG_DEFEATED_BRUNO
	call PokemonLeague_EventScript_OpenDoor
	msgbox JohtoLeague_DorisRoom_Text_PostBattle
	release
	end

JohtoLeague_DorisRoom_EventScript_PostBattle::
	msgbox JohtoLeague_DorisRoom_Text_PostBattle
	release
	end

JohtoLeague_DorisRoom_EventScript_Battle::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_DORI, JohtoLeague_DorisRoom_Text_Defeat
	return

JohtoLeague_DorisRoom_EventScript_Rematch::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_DORI_REMATCH, JohtoLeague_DorisRoom_Text_Defeat
	return
