RuinsOfAlph_OmanyteChamber_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, RuinsOfAlph_OmanyteChamber_OnLoad
	map_script MAP_SCRIPT_ON_FRAME_TABLE, RuinsOfAlph_OmanyteChamber_OnFrame
	.byte 0

@ Pokémon Reclamation: Crystal's chamber. The .bin has the wall closed and the floor whole.
RuinsOfAlph_OmanyteChamber_OnLoad:
	call_if_set FLAG_SAW_WALL_OPEN_IN_OMANYTE_CHAMBER, RuinsOfAlph_OmanyteChamber_EventScript_SetWallOpen
	call_if_set FLAG_SOLVED_OMANYTE_PUZZLE, RuinsOfAlph_OmanyteChamber_EventScript_SetFloorHoles
	end

RuinsOfAlph_OmanyteChamber_EventScript_SetWallOpen::
	setmetatile 6, 1, METATILE_RUINS_OF_ALPH_WALL_OPEN, FALSE
	return

RuinsOfAlph_OmanyteChamber_EventScript_SetFloorHoles::
	setmetatile 5, 4, METATILE_RUINS_OF_ALPH_FLOOR_HOLE, FALSE
	setmetatile 6, 4, METATILE_RUINS_OF_ALPH_FLOOR_HOLE, FALSE
	return

RuinsOfAlph_OmanyteChamber_OnFrame:
	map_script_2 VAR_TEMP_1, 0, RuinsOfAlph_OmanyteChamber_EventScript_CheckWall
	.2byte 0

RuinsOfAlph_OmanyteChamber_EventScript_CheckWall::
	setvar VAR_TEMP_1, 1
	goto_if_set FLAG_WALL_OPENED_IN_OMANYTE_CHAMBER, RuinsOfAlph_OmanyteChamber_EventScript_TryShowWall
	checkitem ITEM_WATER_STONE
	goto_if_eq VAR_RESULT, TRUE, RuinsOfAlph_OmanyteChamber_EventScript_WallOpens
	setvar VAR_0x8004, ITEM_WATER_STONE
	specialvar VAR_RESULT, PartyMonHoldsItem
	goto_if_eq VAR_RESULT, TRUE, RuinsOfAlph_OmanyteChamber_EventScript_WallOpens
	end

RuinsOfAlph_OmanyteChamber_EventScript_WallOpens::
	setflag FLAG_WALL_OPENED_IN_OMANYTE_CHAMBER
RuinsOfAlph_OmanyteChamber_EventScript_TryShowWall::
	goto_if_unset FLAG_WALL_OPENED_IN_OMANYTE_CHAMBER, RuinsOfAlph_OmanyteChamber_EventScript_End
	goto_if_set FLAG_SAW_WALL_OPEN_IN_OMANYTE_CHAMBER, RuinsOfAlph_OmanyteChamber_EventScript_End
	lockall
	call RuinsOfAlph_OmanyteChamber_EventScript_OpenWall
	releaseall
RuinsOfAlph_OmanyteChamber_EventScript_End::
	end

RuinsOfAlph_OmanyteChamber_EventScript_OpenWall::
	delay 30
	call RuinsOfAlph_EventScript_Tremor
	call RuinsOfAlph_EventScript_PlayerSurprised
	playse SE_M_STRENGTH
	setmetatile 6, 1, METATILE_RUINS_OF_ALPH_WALL_OPEN, FALSE
	special DrawWholeMapView
	call RuinsOfAlph_EventScript_BigTremor
	setflag FLAG_SAW_WALL_OPEN_IN_OMANYTE_CHAMBER
	return

RuinsOfAlph_OmanyteChamber_EventScript_Puzzle::
	lockall
	setvar VAR_0x8004, UNOWN_PUZZLE_OMANYTE
	special UnownPuzzle
	waitstate
	goto_if_eq VAR_RESULT, TRUE, RuinsOfAlph_OmanyteChamber_EventScript_PuzzleSolved
	releaseall
	end

RuinsOfAlph_OmanyteChamber_EventScript_PuzzleSolved::
	setflag FLAG_SOLVED_OMANYTE_PUZZLE
	msgbox RuinsOfAlph_OmanyteChamber_Text_Word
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
	warp MAP_RUINS_OF_ALPH_INNER_CHAMBER, 6
	waitstate
	releaseall
	end

RuinsOfAlph_OmanyteChamber_EventScript_Description::
	msgbox RuinsOfAlph_OmanyteChamber_Text_Description, MSGBOX_SIGN
	end

RuinsOfAlph_OmanyteChamber_EventScript_Wall::
	goto_if_set FLAG_SAW_WALL_OPEN_IN_OMANYTE_CHAMBER, RuinsOfAlph_OmanyteChamber_EventScript_WallHole
	msgbox RuinsOfAlph_OmanyteChamber_Text_Word, MSGBOX_SIGN
	end

RuinsOfAlph_OmanyteChamber_EventScript_WallHole::
	msgbox RuinsOfAlph_Text_WallHole, MSGBOX_SIGN
	end


RuinsOfAlph_OmanyteChamber_EventScript_AncientReplica::
	msgbox RuinsOfAlph_OmanyteChamber_Text_AncientReplica, MSGBOX_SIGN
	end
