GoldenrodUnderground_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, GoldenrodUnderground_OnLoad
	.byte 0

GoldenrodUnderground_OnLoad::
	call_if_set FLAG_USED_BASEMENT_KEY, GoldenrodUnderground_EventScript_OpenBasement
	end

GoldenrodUnderground_EventScript_OpenBasement::
	setmetatile 13, 8, 0x2C9, FALSE
	return

GoldenrodUnderground_EventScript_Donald::
	trainerbattle_single TRAINER_POKEMANIAC_DONALD, GoldenrodUnderground_Text_DonaldSeen, GoldenrodUnderground_Text_DonaldBeaten
	msgbox GoldenrodUnderground_Text_DonaldAfter, MSGBOX_AUTOCLOSE
	end

GoldenrodUnderground_EventScript_Teru::
	trainerbattle_single TRAINER_SUPER_NERD_TERU, GoldenrodUnderground_Text_TeruSeen, GoldenrodUnderground_Text_TeruBeaten
	msgbox GoldenrodUnderground_Text_TeruAfter, MSGBOX_AUTOCLOSE
	end

GoldenrodUnderground_EventScript_Issac::
	trainerbattle_single TRAINER_POKEMANIAC_ISSAC, GoldenrodUnderground_Text_IssacSeen, GoldenrodUnderground_Text_IssacBeaten
	msgbox GoldenrodUnderground_Text_IssacAfter, MSGBOX_AUTOCLOSE
	end

GoldenrodUnderground_EventScript_Eric::
	trainerbattle_single TRAINER_SUPER_NERD_ERIC, GoldenrodUnderground_Text_EricSeen, GoldenrodUnderground_Text_EricBeaten
	msgbox GoldenrodUnderground_Text_EricAfter, MSGBOX_AUTOCLOSE
	end

GoldenrodUnderground_EventScript_Granny::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart GoldenrodUnderground_EventScript_Granny_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
GoldenrodUnderground_EventScript_Granny_Items::
	.2byte ITEM_ENERGY_POWDER
	.2byte ITEM_ENERGY_ROOT
	.2byte ITEM_HEAL_POWDER
	.2byte ITEM_REVIVAL_HERB
	.2byte ITEM_NONE
	release
	end

@ The basement staircase: shut until the BASEMENT KEY (from the false DIRECTOR on 5F) opens it.
GoldenrodUnderground_EventScript_BasementDoor::
	goto_if_set FLAG_USED_BASEMENT_KEY, GoldenrodUnderground_EventScript_BasementDoorEnd
	lockall
	checkitem ITEM_BASEMENT_KEY
	goto_if_eq VAR_RESULT, TRUE, GoldenrodUnderground_EventScript_BasementDoorOpen
	msgbox GoldenrodUnderground_Text_DoorLocked
	releaseall
	end

GoldenrodUnderground_EventScript_BasementDoorOpen::
	playse SE_UNLOCK
	waitse
	setflag FLAG_USED_BASEMENT_KEY
	call GoldenrodUnderground_EventScript_OpenBasement
	special DrawWholeMapView
	msgbox GoldenrodUnderground_Text_DoorOpened
	releaseall
GoldenrodUnderground_EventScript_BasementDoorEnd::
	end
