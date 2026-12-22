PokemonLeague_HallOfFame_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, PokemonLeague_HallOfFame_OnFrame
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, PokemonLeague_HallOfFame_OnWarp
	map_script MAP_SCRIPT_ON_TRANSITION, PokemonLeague_HallOfFame_OnTransition
	.byte 0

@ Pokémon Reclamation: LANCE leads the player here in the Masters League.
PokemonLeague_HallOfFame_OnTransition::
	setvar VAR_OBJ_GFX_ID_1, OBJ_EVENT_GFX_PROF_OAK
	goto_if_lt VAR_MASTERS_LEAGUE, 2, PokemonLeague_HallOfFame_EventScript_End
	setvar VAR_OBJ_GFX_ID_1, OBJ_EVENT_GFX_LANCE
PokemonLeague_HallOfFame_EventScript_End::
	end

PokemonLeague_HallOfFame_OnWarp::
	map_script_2 VAR_TEMP_1, 0, PokemonLeague_HallOfFame_EventScript_TurnPlayerNorth
	.2byte 0

PokemonLeague_HallOfFame_EventScript_TurnPlayerNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

PokemonLeague_HallOfFame_OnFrame::
	map_script_2 VAR_TEMP_1, 0, PokemonLeague_HallOfFame_EventScript_EnterRoom
	.2byte 0

PokemonLeague_HallOfFame_EventScript_EnterRoom::
	lockall
	textcolor NPC_TEXT_COLOR_MALE
	applymovement LOCALID_PLAYER, PokemonLeague_HallOfFame_Movement_EnterRoom
	waitmovement 0
	applymovement LOCALID_HALL_OF_FAME_PROF_OAK, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	delay 18
	call_if_lt VAR_MASTERS_LEAGUE, 2, PokemonLeague_HallOfFame_EventScript_OakSpeaks
	call_if_ge VAR_MASTERS_LEAGUE, 2, PokemonLeague_HallOfFame_EventScript_LanceSpeaks
	closemessage
	applymovement LOCALID_HALL_OF_FAME_PROF_OAK, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 20
	dofieldeffect FLDEFF_HALL_OF_FAME_RECORD
	waitfieldeffect FLDEFF_HALL_OF_FAME_RECORD
	delay 40
	setvar VAR_TEMP_1, 1
	call EventScript_SetDefeatedEliteFourFlagsVars
	setrespawn HEAL_LOCATION_PALLET_TOWN
	call_if_ge VAR_MASTERS_LEAGUE, 2, PokemonLeague_HallOfFame_EventScript_WonMastersLeague
	fadescreenspeed FADE_TO_BLACK, 24
	special EnterHallOfFame
	waitstate
	releaseall
	end

PokemonLeague_HallOfFame_Movement_EnterRoom::
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

PokemonLeague_HallOfFame_EventScript_OakSpeaks::
	msgbox PokemonLeague_HallOfFame_Text_OakCongratulations
	return

PokemonLeague_HallOfFame_EventScript_LanceSpeaks::
	goto_if_eq VAR_MASTERS_LEAGUE, 5, PokemonLeague_HallOfFame_EventScript_LanceNamesMaster
	goto_if_ge VAR_MASTERS_LEAGUE, 4, PokemonLeague_HallOfFame_EventScript_LanceSpeaksAgain
	msgbox PokemonLeague_HallOfFame_Text_LanceCongratulations
	return

PokemonLeague_HallOfFame_EventScript_LanceSpeaksAgain::
	msgbox PokemonLeague_HallOfFame_Text_LanceAgain
	return

PokemonLeague_HallOfFame_EventScript_LanceNamesMaster::
	msgbox PokemonLeague_HallOfFame_Text_LanceNamesMaster
	playfanfare MUS_OBTAIN_BADGE
	message PokemonLeague_HallOfFame_Text_PlayerIsMaster
	waitfanfare
	waitbuttonpress
	return

@ VAR_MASTERS_LEAGUE 5: BLUE has just been beaten. The credits roll (FLAG_TEMP_6, HallOfFameEndsAtPlateau)
@ and CONTINUE starts at home. Every other win of the Masters League ends in the Plateau's POKeMON CENTER.
PokemonLeague_HallOfFame_EventScript_WonMastersLeague::
	goto_if_eq VAR_MASTERS_LEAGUE, 5, PokemonLeague_HallOfFame_EventScript_PlayerIsMaster
	setrespawn HEAL_LOCATION_INDIGO_PLATEAU
	goto_if_ge VAR_MASTERS_LEAGUE, 4, EventScript_Return
	setvar VAR_MASTERS_LEAGUE, 4
	return

PokemonLeague_HallOfFame_EventScript_PlayerIsMaster::
	setvar VAR_MASTERS_LEAGUE, 6
	setflag FLAG_TEMP_6
	return
