MahoganyTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MahoganyTown_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MahoganyTown_OnFrame
	.byte 0

@ The man on the east road is there only during the Radio Tower takeover.
MahoganyTown_OnTransition::
	call RadioTower_EventScript_HidePeople
	@ the way home: OAK, LANCE and his DRAGONITE wait outside the shop once the Reclamation is won
	setflag FLAG_HIDE_MAHOGANY_HOMECOMING
	call_if_eq VAR_RECLAMATION_SCENE, 3, MahoganyTown_EventScript_ShowHomecoming
	call_if_eq VAR_RECLAMATION_SCENE, 4, MahoganyTown_EventScript_ShowHomecoming
	end

MahoganyTown_EventScript_ShowHomecoming::
	clearflag FLAG_HIDE_MAHOGANY_HOMECOMING
	return

MahoganyTown_OnFrame::
	map_script_2 VAR_MAP_SCENE_MAHOGANY_TOWN, 1, MahoganyTown_EventScript_Broadcast
	map_script_2 VAR_RECLAMATION_SCENE, 3, MahoganyTown_EventScript_Homecoming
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

@ Crystal's two lines, and between the RADIO TOWER and CLAIR's badge one that says where the road goes: three
@ of three blind playtesters did not know (issue 77).
MahoganyTown_EventScript_Gramps::
	lock
	faceplayer
	goto_if_unset FLAG_CLEARED_ROCKET_HIDEOUT, MahoganyTown_EventScript_GrampsGyarados
	goto_if_unset FLAG_CLEARED_RADIO_TOWER, MahoganyTown_EventScript_GrampsMagikarp
	goto_if_set FLAG_JOHTO_BADGE08_GET, MahoganyTown_EventScript_GrampsMagikarp
	msgbox MahoganyTown_Text_GrampsRoadEast
	release
	end

MahoganyTown_EventScript_GrampsGyarados::
	msgbox MahoganyTown_Text_Gramps
	release
	end

MahoganyTown_EventScript_GrampsMagikarp::
	msgbox MahoganyTown_Text_GrampsMagikarp
	release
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

@ ---- Pokémon Reclamation, the way home (the project owner's, 2026-12-09): the Reclamation won
@ (VAR_RECLAMATION_SCENE 3), the player comes up out of the shop (the hideout's only way out, so
@ they stand below its door at (11,8)) and PROF. OAK and LANCE are waiting. OAK offers to take the
@ player home to PALLET TOWN on LANCE's DRAGONITE. NO: they wait here (4) and either asks again.
@ YES: PALLET TOWN, in front of the player's house (5), where the scene goes on. ----
MahoganyTown_EventScript_Homecoming::
	lockall
	textcolor NPC_TEXT_COLOR_MALE
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	playse SE_PIN
	applymovement LOCALID_MAHOGANY_PROF_OAK, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_MAHOGANY_PROF_OAK, Common_Movement_WalkUp
	waitmovement 0
	msgbox MahoganyTown_Text_OakFoundYou
	msgbox MahoganyTown_Text_LanceRocketsFinished
	setvar VAR_RECLAMATION_SCENE, 4
	goto MahoganyTown_EventScript_HomecomingOffer

MahoganyTown_EventScript_HomecomingOak::
MahoganyTown_EventScript_HomecomingLance::
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_MALE
MahoganyTown_EventScript_HomecomingOffer::
	msgbox MahoganyTown_Text_OakShallWeGoHome, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MahoganyTown_EventScript_HomecomingWait
	msgbox MahoganyTown_Text_LanceHoldOn
	closemessage
	playmoncry SPECIES_DRAGONITE, CRY_MODE_NORMAL
	waitmoncry
	setvar VAR_RECLAMATION_SCENE, 5
	warp MAP_PALLET_TOWN, 6, 8
	waitstate
	releaseall
	end

MahoganyTown_EventScript_HomecomingWait::
	msgbox MahoganyTown_Text_OakWeWillWait
	releaseall
	end

MahoganyTown_EventScript_HomecomingDragonite::
	lock
	faceplayer
	playmoncry SPECIES_DRAGONITE, CRY_MODE_NORMAL
	msgbox MahoganyTown_Text_Dragonite
	waitmoncry
	release
	end
