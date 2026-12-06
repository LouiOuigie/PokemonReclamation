MahoganyTown_Mart_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MahoganyTown_Mart_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, MahoganyTown_Mart_OnLoad
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MahoganyTown_Mart_OnFrame
	.byte 0

@ Lance and his DRAGONITE are here only while he waits for the player (VAR_MAP_SCENE_MAHOGANY_MART
@ 1); the GRANNY only once the Rockets are gone.
MahoganyTown_Mart_OnTransition::
	setflag FLAG_HIDE_MAHOGANY_MART_LANCE
	call_if_eq VAR_MAP_SCENE_MAHOGANY_MART, 1, MahoganyTown_Mart_EventScript_ShowLance
	setflag FLAG_HIDE_MAHOGANY_MART_GRANNY
	call_if_set FLAG_CLEARED_ROCKET_HIDEOUT, MahoganyTown_Mart_EventScript_ShowGranny
	end

MahoganyTown_Mart_EventScript_ShowLance::
	clearflag FLAG_HIDE_MAHOGANY_MART_LANCE
	return

MahoganyTown_Mart_EventScript_ShowGranny::
	clearflag FLAG_HIDE_MAHOGANY_MART_GRANNY
	return

MahoganyTown_Mart_OnLoad::
	call_if_set FLAG_UNCOVERED_MAHOGANY_MART_STAIRS, MahoganyTown_Mart_EventScript_OpenStairs
	end

MahoganyTown_Mart_EventScript_OpenStairs::
	setmetatile 7, 0, 0x287, TRUE
	setmetatile 7, 1, 0x2C9, FALSE
	setmetatile 7, 2, 0x284, FALSE
	setmetatile 8, 0, 0x2C3, TRUE
	setmetatile 9, 0, 0x2C4, TRUE
	setmetatile 8, 1, 0x2C5, TRUE
	setmetatile 9, 1, 0x2C6, TRUE
	setmetatile 8, 2, 0x2C7, TRUE
	setmetatile 9, 2, 0x2C8, TRUE
	return

MahoganyTown_Mart_OnFrame::
	map_script_2 VAR_MAP_SCENE_MAHOGANY_MART, 1, MahoganyTown_Mart_EventScript_Lance
	.2byte 0

MahoganyTown_Mart_EventScript_Pharmacist::
	goto_if_set FLAG_DECIDED_TO_HELP_LANCE, MahoganyTown_Mart_EventScript_PharmacistFound
	goto MahoganyTown_Mart_EventScript_PharmacistMart

MahoganyTown_Mart_EventScript_PharmacistFound::
	msgbox MahoganyTown_Mart_Text_PharmacistFound, MSGBOX_NPC
	end

MahoganyTown_Mart_EventScript_BlackBelt::
	goto_if_set FLAG_DECIDED_TO_HELP_LANCE, MahoganyTown_Mart_EventScript_BlackBeltFound
	msgbox MahoganyTown_Mart_Text_BlackBelt, MSGBOX_NPC
	end

MahoganyTown_Mart_EventScript_BlackBeltFound::
	msgbox MahoganyTown_Mart_Text_BlackBeltFound, MSGBOX_NPC
	end

@ ---- Lance uncovers the stairs (Crystal's MahoganyMart1FLanceUncoversStaircaseScript). The player
@ comes in at (4,7); Lance (5,6), his DRAGONITE (4,5), the BLACK BELT (6,5). ----
MahoganyTown_Mart_EventScript_Lance::
	lockall
	delay 15
	msgbox MahoganyTown_Mart_Text_HyperBeam
	closemessage
	playse SE_M_MEGA_KICK
	applymovement LOCALID_MAHOGANY_MART_DRAGONITE, MahoganyTown_Mart_EventScript_Lance_Movement_DragoniteTackle
	waitmovement 0
	applymovement LOCALID_MAHOGANY_MART_BLACK_BELT, MahoganyTown_Mart_EventScript_Lance_Movement_BlackBeltKnockedBack
	waitmovement 0
	delay 15
	removeobject LOCALID_MAHOGANY_MART_DRAGONITE
	delay 15
	applymovement LOCALID_MAHOGANY_MART_LANCE, MahoganyTown_Mart_EventScript_Lance_Movement_LanceToPlayer
	waitmovement 0
	msgbox MahoganyTown_Mart_Text_Radio
	closemessage
	applymovement LOCALID_MAHOGANY_MART_LANCE, MahoganyTown_Mart_EventScript_Lance_Movement_LanceToFridge
	waitmovement 0
	msgbox MahoganyTown_Mart_Text_Stairs
	closemessage
	applymovement LOCALID_MAHOGANY_MART_PHARMACIST, Common_Movement_ExclamationMark
	waitmovement 0
	playse SE_FAINT
	setmetatile 7, 0, 0x287, TRUE
	setmetatile 7, 1, 0x2C9, FALSE
	setmetatile 7, 2, 0x284, FALSE
	setmetatile 8, 0, 0x2C3, TRUE
	setmetatile 9, 0, 0x2C4, TRUE
	setmetatile 8, 1, 0x2C5, TRUE
	setmetatile 9, 1, 0x2C6, TRUE
	setmetatile 8, 2, 0x2C7, TRUE
	setmetatile 9, 2, 0x2C8, TRUE
	special DrawWholeMapView
	setflag FLAG_UNCOVERED_MAHOGANY_MART_STAIRS
	waitse
	applymovement LOCALID_MAHOGANY_MART_LANCE, Common_Movement_FaceDown
	waitmovement 0
	msgbox MahoganyTown_Mart_Text_SplitUp
	closemessage
	applymovement LOCALID_MAHOGANY_MART_LANCE, MahoganyTown_Mart_EventScript_Lance_Movement_LanceDownStairs
	waitmovement 0
	playse SE_EXIT
	removeobject LOCALID_MAHOGANY_MART_LANCE
	setflag FLAG_HIDE_MAHOGANY_MART_LANCE
	setvar VAR_MAP_SCENE_MAHOGANY_MART, 2
	waitse
	releaseall
	end

MahoganyTown_Mart_EventScript_Lance_Movement_DragoniteTackle::
	lock_facing_direction
	walk_fast_right
	walk_fast_left
	unlock_facing_direction
	step_end

MahoganyTown_Mart_EventScript_Lance_Movement_BlackBeltKnockedBack::
	lock_facing_direction
	jump_down
	unlock_facing_direction
	face_down
	face_left
	face_up
	face_right
	step_end

MahoganyTown_Mart_EventScript_Lance_Movement_LanceToPlayer::
	walk_slow_left
	face_down
	step_end

MahoganyTown_Mart_EventScript_Lance_Movement_LanceToFridge::
	walk_up
	walk_up
	walk_up
	walk_up
	walk_right
	walk_right
	face_right
	step_end

MahoganyTown_Mart_EventScript_Lance_Movement_LanceDownStairs::
	walk_right
	walk_up
	walk_right
	step_end

MahoganyTown_Mart_EventScript_Granny::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart MahoganyTown_Mart_EventScript_Granny_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
MahoganyTown_Mart_EventScript_Granny_Items::
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_REVIVE
	.2byte ITEM_NONE
	release
	end

MahoganyTown_Mart_EventScript_PharmacistMart::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart MahoganyTown_Mart_EventScript_Pharmacist_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
MahoganyTown_Mart_EventScript_Pharmacist_Items::
	.2byte ITEM_TINY_MUSHROOM
	.2byte ITEM_POKE_BALL
	.2byte ITEM_POTION
	.2byte ITEM_NONE
	release
	end
