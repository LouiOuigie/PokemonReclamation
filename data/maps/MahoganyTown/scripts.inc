MahoganyTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MahoganyTown_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MahoganyTown_OnFrame
	.byte 0

@ The man on the east road is there only during the Radio Tower takeover.
MahoganyTown_OnTransition::
	call RadioTower_EventScript_HidePeople
	end

MahoganyTown_OnFrame::
	map_script_2 VAR_MAP_SCENE_MAHOGANY_TOWN, 1, MahoganyTown_EventScript_Broadcast
	.2byte 0

@ ---- The Rockets' broadcast (Crystal's takeover message on the radio), on leaving Pryce's Gym with
@ the GLACIERBADGE: the takeover starts. ----
MahoganyTown_EventScript_Broadcast::
	lockall
	playbgm MUS_ENCOUNTER_ROCKET, 0
	msgbox MahoganyTown_Text_Broadcast
	closemessage
	setflag FLAG_RADIO_TOWER_TAKEOVER
	setvar VAR_MAP_SCENE_MAHOGANY_TOWN, 2
	clearflag FLAG_TEMP_1
	addobject LOCALID_MAHOGANY_ROAD_BLOCKER
	fadedefaultbgm
	releaseall
	end

MahoganyTown_EventScript_RoadBlocker::
	msgbox MahoganyTown_Text_RoadBlocker, MSGBOX_NPC
	end

MahoganyTown_EventScript_Merchant::
	msgbox MahoganyTown_Text_Merchant, MSGBOX_NPC
	end

MahoganyTown_EventScript_Gramps::
	msgbox MahoganyTown_Text_Gramps, MSGBOX_NPC
	end

MahoganyTown_EventScript_Fisher::
	msgbox MahoganyTown_Text_Fisher, MSGBOX_NPC
	end

MahoganyTown_EventScript_Lass::
	msgbox MahoganyTown_Text_Lass, MSGBOX_NPC
	end

MahoganyTown_EventScript_Sign::
	msgbox MahoganyTown_Text_Sign, MSGBOX_SIGN
	end

MahoganyTown_EventScript_RageCandyBarSign::
	msgbox MahoganyTown_Text_RageCandyBarSign, MSGBOX_SIGN
	end

MahoganyTown_EventScript_GymSign::
	msgbox MahoganyTown_Text_GymSign, MSGBOX_SIGN
	end
