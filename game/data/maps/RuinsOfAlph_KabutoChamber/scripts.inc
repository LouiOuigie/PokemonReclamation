RuinsOfAlph_KabutoChamber_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, RuinsOfAlph_KabutoChamber_OnLoad
	map_script MAP_SCRIPT_ON_FRAME_TABLE, RuinsOfAlph_KabutoChamber_OnFrame
	.byte 0

@ Pokémon Reclamation: Crystal's chamber. The .bin has the wall closed and the floor whole.
RuinsOfAlph_KabutoChamber_OnLoad:
	call_if_set FLAG_SAW_WALL_OPEN_IN_KABUTO_CHAMBER, RuinsOfAlph_KabutoChamber_EventScript_SetWallOpen
	call_if_set FLAG_SOLVED_KABUTO_PUZZLE, RuinsOfAlph_KabutoChamber_EventScript_SetFloorHoles
	end

RuinsOfAlph_KabutoChamber_EventScript_SetWallOpen::
	setmetatile 6, 1, METATILE_RUINS_OF_ALPH_WALL_OPEN, FALSE
	return

RuinsOfAlph_KabutoChamber_EventScript_SetFloorHoles::
	setmetatile 5, 4, METATILE_RUINS_OF_ALPH_FLOOR_HOLE, FALSE
	setmetatile 6, 4, METATILE_RUINS_OF_ALPH_FLOOR_HOLE, FALSE
	return

RuinsOfAlph_KabutoChamber_OnFrame:
	map_script_2 VAR_TEMP_1, 0, RuinsOfAlph_KabutoChamber_EventScript_CheckWall
	.2byte 0

RuinsOfAlph_KabutoChamber_EventScript_CheckWall::
	setvar VAR_TEMP_1, 1
	goto_if_unset FLAG_WALL_OPENED_IN_KABUTO_CHAMBER, RuinsOfAlph_KabutoChamber_EventScript_End
	goto_if_set FLAG_SAW_WALL_OPEN_IN_KABUTO_CHAMBER, RuinsOfAlph_KabutoChamber_EventScript_End
	lockall
	call RuinsOfAlph_KabutoChamber_EventScript_OpenWall
	releaseall
RuinsOfAlph_KabutoChamber_EventScript_End::
	end

RuinsOfAlph_KabutoChamber_EventScript_OpenWall::
	delay 30
	call RuinsOfAlph_EventScript_Tremor
	call RuinsOfAlph_EventScript_PlayerSurprised
	playse SE_M_STRENGTH
	setmetatile 6, 1, METATILE_RUINS_OF_ALPH_WALL_OPEN, FALSE
	special DrawWholeMapView
	call RuinsOfAlph_EventScript_BigTremor
	setflag FLAG_SAW_WALL_OPEN_IN_KABUTO_CHAMBER
	return

RuinsOfAlph_KabutoChamber_EventScript_Puzzle::
	lockall
	setvar VAR_0x8004, UNOWN_PUZZLE_KABUTO
	special UnownPuzzle
	waitstate
	goto_if_eq VAR_RESULT, TRUE, RuinsOfAlph_KabutoChamber_EventScript_PuzzleSolved
	releaseall
	end

RuinsOfAlph_KabutoChamber_EventScript_PuzzleSolved::
	setflag FLAG_SOLVED_KABUTO_PUZZLE
	msgbox RuinsOfAlph_KabutoChamber_Text_Word
	closemessage
	call RuinsOfAlph_EventScript_Tremor
	call RuinsOfAlph_EventScript_PlayerSurprised
	setmetatile 5, 4, METATILE_RUINS_OF_ALPH_FLOOR_HOLE, FALSE
	setmetatile 6, 4, METATILE_RUINS_OF_ALPH_FLOOR_HOLE, FALSE
	special DrawWholeMapView
	playse SE_M_STRENGTH
	call RuinsOfAlph_EventScript_BigTremor
	playse SE_FALL
	waitse
	warp MAP_RUINS_OF_ALPH_INNER_CHAMBER, 4
	waitstate
	releaseall
	end

RuinsOfAlph_KabutoChamber_EventScript_Description::
	msgbox RuinsOfAlph_KabutoChamber_Text_Description, MSGBOX_SIGN
	end

RuinsOfAlph_KabutoChamber_EventScript_Wall::
	goto_if_set FLAG_SAW_WALL_OPEN_IN_KABUTO_CHAMBER, RuinsOfAlph_KabutoChamber_EventScript_WallHole
	msgbox RuinsOfAlph_KabutoChamber_Text_Word, MSGBOX_SIGN
	end

RuinsOfAlph_KabutoChamber_EventScript_WallHole::
	msgbox RuinsOfAlph_Text_WallHole, MSGBOX_SIGN
	end


RuinsOfAlph_KabutoChamber_EventScript_AncientReplica::
	msgbox RuinsOfAlph_KabutoChamber_Text_AncientReplica, MSGBOX_SIGN
	end

RuinsOfAlph_KabutoChamber_EventScript_Receptionist::
	msgbox RuinsOfAlph_KabutoChamber_Text_WelcomeToThisChamber, MSGBOX_NPC
	end

RuinsOfAlph_KabutoChamber_EventScript_Scientist::
	lock
	faceplayer
	msgbox RuinsOfAlph_KabutoChamber_Text_CrypticPatterns
	turnobject LOCALID_KABUTO_CHAMBER_SCIENTIST, DIR_NORTH
	release
	end
