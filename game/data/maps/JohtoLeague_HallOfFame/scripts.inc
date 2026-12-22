@ Pokémon Reclamation: the Johto team enters FireRed's Hall of Fame. No credits follow (special
@ EnterHallOfFame, while the Lockout lasts, puts the player back in the Plateau's POKeMON CENTER):
@ the story goes on to the Reclamation.
JohtoLeague_HallOfFame_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, JohtoLeague_HallOfFame_OnFrame
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, JohtoLeague_HallOfFame_OnWarp
	.byte 0

JohtoLeague_HallOfFame_OnWarp::
	map_script_2 VAR_TEMP_1, 0, PokemonLeague_HallOfFame_EventScript_TurnPlayerNorth
	.2byte 0

JohtoLeague_HallOfFame_OnFrame::
	map_script_2 VAR_TEMP_1, 0, JohtoLeague_HallOfFame_EventScript_EnterRoom
	.2byte 0

JohtoLeague_HallOfFame_EventScript_EnterRoom::
	lockall
	textcolor NPC_TEXT_COLOR_MALE
	applymovement LOCALID_PLAYER, PokemonLeague_HallOfFame_Movement_EnterRoom
	waitmovement 0
	applymovement LOCALID_JOHTO_HALL_OF_FAME_PROF_OAK, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	delay 18
	msgbox JohtoLeague_HallOfFame_Text_OakCongratulations
	closemessage
	applymovement LOCALID_JOHTO_HALL_OF_FAME_PROF_OAK, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 20
	dofieldeffect FLDEFF_HALL_OF_FAME_RECORD
	waitfieldeffect FLDEFF_HALL_OF_FAME_RECORD
	delay 40
	setvar VAR_TEMP_1, 1
	setflag FLAG_BEAT_JOHTO_LEAGUE
	@ the first time, LANCE is waiting in the Plateau's POKeMON CENTER with news of MAX
	call_if_eq VAR_RECLAMATION_SCENE, 0, JohtoLeague_HallOfFame_EventScript_StartReclamation
	call EventScript_ResetEliteFour
	call EventScript_ResetLegendaries  @ HO-OH, knocked out, is back on the Tin Tower
	setrespawn HEAL_LOCATION_INDIGO_PLATEAU
	fadescreenspeed FADE_TO_BLACK, 24
	special EnterHallOfFame
	waitstate
	releaseall
	end

JohtoLeague_HallOfFame_EventScript_StartReclamation::
	setvar VAR_RECLAMATION_SCENE, 1
	return
