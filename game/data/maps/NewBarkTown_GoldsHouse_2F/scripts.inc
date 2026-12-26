NewBarkTown_GoldsHouse_2F_MapScripts::
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, NewBarkTown_GoldsHouse_2F_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, NewBarkTown_GoldsHouse_2F_OnFrame
	.byte 0

@ The start of the Johto campaign: the player wakes up in GOLD's bed after the Theft (src/castaway.c).
NewBarkTown_GoldsHouse_2F_OnWarp::
	map_script_2 VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_IN_BED, NewBarkTown_GoldsHouse_2F_EventScript_Asleep
	.2byte 0

NewBarkTown_GoldsHouse_2F_EventScript_Asleep::
	setvar VAR_0x8004, CASTAWAY_ASLEEP
	special SetPlayerCastaway
	end

NewBarkTown_GoldsHouse_2F_OnFrame::
	map_script_2 VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_IN_BED, NewBarkTown_GoldsHouse_2F_EventScript_WakeUp
	.2byte 0

NewBarkTown_GoldsHouse_2F_EventScript_WakeUp::
	lockall
	delay 90
	setvar VAR_0x8004, CASTAWAY_AWAKE
	special SetPlayerCastaway
	delay 50
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox NewBarkTown_GoldsHouse_2F_Text_ComingTo
	closemessage
	setvar VAR_0x8004, CASTAWAY_UP
	special SetPlayerCastaway
	applymovement LOCALID_PLAYER, NewBarkTown_GoldsHouse_2F_Movement_GetUp
	waitmovement 0
	setvar VAR_CASTAWAY_SCENE, CASTAWAY_SCENE_UPSTAIRS
	releaseall
	end

NewBarkTown_GoldsHouse_2F_Movement_GetUp::
	jump_right
	delay_16
	walk_in_place_faster_left
	delay_16
	walk_in_place_faster_down
	step_end

NewBarkTown_GoldsHouse_2F_EventScript_PC::
	msgbox NewBarkTown_GoldsHouse_2F_Text_PC, MSGBOX_SIGN
	end

NewBarkTown_GoldsHouse_2F_EventScript_Radio::
	msgbox NewBarkTown_GoldsHouse_2F_Text_Radio, MSGBOX_SIGN
	end

NewBarkTown_GoldsHouse_2F_EventScript_Bookshelf::
	msgbox NewBarkTown_GoldsHouse_2F_Text_Bookshelf, MSGBOX_SIGN
	end

NewBarkTown_GoldsHouse_2F_EventScript_Poster::
	msgbox NewBarkTown_GoldsHouse_2F_Text_Poster, MSGBOX_SIGN
	end

NewBarkTown_GoldsHouse_2F_EventScript_TV::
	msgbox NewBarkTown_GoldsHouse_2F_Text_TV, MSGBOX_SIGN
	end

NewBarkTown_GoldsHouse_2F_EventScript_GameConsole::
	msgbox NewBarkTown_GoldsHouse_2F_Text_GameConsole, MSGBOX_SIGN
	end

NewBarkTown_GoldsHouse_2F_EventScript_Bed::
	msgbox NewBarkTown_GoldsHouse_2F_Text_Bed, MSGBOX_SIGN
	end
