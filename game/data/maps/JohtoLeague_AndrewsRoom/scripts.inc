@ Pokémon Reclamation: the Johto League (ADR 0009). The four rooms share FireRed's League state: the
@ FLAG_DEFEATED_* flags (this room's is FLAG_DEFEATED_AGATHA) and VAR_MAP_SCENE_POKEMON_LEAGUE,
@ which a whiteout or the Hall of Fame resets for either League.
JohtoLeague_AndrewsRoom_MapScripts::
	map_script MAP_SCRIPT_ON_RESUME, JohtoLeague_AndrewsRoom_OnResume
	map_script MAP_SCRIPT_ON_LOAD, JohtoLeague_AndrewsRoom_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, JohtoLeague_AndrewsRoom_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, JohtoLeague_AndrewsRoom_OnFrame
	.byte 0

JohtoLeague_AndrewsRoom_OnResume::
	setvar VAR_0x8004, 2
	call PokemonLeague_EventScript_DoLightingEffect
	end

JohtoLeague_AndrewsRoom_OnLoad::
	call_if_set FLAG_DEFEATED_AGATHA, PokemonLeague_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, 3, PokemonLeague_EventScript_CloseEntry
	end

JohtoLeague_AndrewsRoom_OnWarp::
	map_script_2 VAR_TEMP_1, 0, JohtoLeague_AndrewsRoom_EventScript_TurnPlayerNorth
	.2byte 0

JohtoLeague_AndrewsRoom_EventScript_TurnPlayerNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

JohtoLeague_AndrewsRoom_OnFrame::
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 2, JohtoLeague_AndrewsRoom_EventScript_EnterRoom
	.2byte 0

JohtoLeague_AndrewsRoom_EventScript_EnterRoom::
	lockall
	call PokemonLeague_EventScript_EnterRoom
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 3
	releaseall
	end

JohtoLeague_AndrewsRoom_EventScript_Andrew::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_AGATHA, JohtoLeague_AndrewsRoom_EventScript_PostBattle
	msgbox JohtoLeague_AndrewsRoom_Text_Intro
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_5
	@ the rematch team (63 to 73) once the Reclamation is won: until then the first team, however often
	call_if_set FLAG_LOCKOUT_ACTIVE, JohtoLeague_AndrewsRoom_EventScript_Battle
	call_if_unset FLAG_LOCKOUT_ACTIVE, JohtoLeague_AndrewsRoom_EventScript_Rematch
	clearflag FLAG_TEMP_5
	setflag FLAG_DEFEATED_AGATHA
	call PokemonLeague_EventScript_OpenDoor
	msgbox JohtoLeague_AndrewsRoom_Text_PostBattle
	release
	end

JohtoLeague_AndrewsRoom_EventScript_PostBattle::
	msgbox JohtoLeague_AndrewsRoom_Text_PostBattle
	release
	end

JohtoLeague_AndrewsRoom_EventScript_Battle::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_ANDREW, JohtoLeague_AndrewsRoom_Text_Defeat
	return

JohtoLeague_AndrewsRoom_EventScript_Rematch::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_ANDREW_REMATCH, JohtoLeague_AndrewsRoom_Text_Defeat
	return
