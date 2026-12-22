VictoryRoadGate_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, VictoryRoadGate_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, VictoryRoadGate_OnFrame
	.byte 0

@ Pokémon Reclamation: the west door, to MT. SILVER, opens once GOLD has been beaten as CHAMPION.
VictoryRoadGate_OnTransition::
	goto_if_ge VAR_MASTERS_LEAGUE, 4, VictoryRoadGate_EventScript_WestDoorOpen
	setvar VAR_TEMP_2, 1
	end

VictoryRoadGate_EventScript_WestDoorOpen::
	setflag FLAG_TEMP_2
	end

@ Crystal's officer checks for eight badges at a trigger by the south door. Here he calls out as the
@ player first walks in (Route 26 cannot be reached without the RISINGBADGE, whose WATERFALL climbs
@ Tohjo Falls, so the refusal is for a player who got here some other way).
VictoryRoadGate_OnFrame::
	map_script_2 VAR_MAP_SCENE_VICTORY_ROAD_GATE, 0, VictoryRoadGate_EventScript_BadgeCheck
	.2byte 0

VictoryRoadGate_EventScript_BadgeCheck::
	lockall
	applymovement LOCALID_VICTORY_ROAD_GATE_OFFICER, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox VictoryRoadGate_Text_OnlyEightBadges
	goto_if_unset FLAG_JOHTO_BADGE08_GET, VictoryRoadGate_EventScript_NotEnough
	msgbox VictoryRoadGate_Text_GoRightThrough
	setvar VAR_MAP_SCENE_VICTORY_ROAD_GATE, 1
	releaseall
	end

VictoryRoadGate_EventScript_NotEnough::
	msgbox VictoryRoadGate_Text_NotEnoughBadges
	warp MAP_ROUTE26, 7, 7
	waitstate
	releaseall
	end

VictoryRoadGate_EventScript_Officer::
	msgbox VictoryRoadGate_Text_GoRightThrough, MSGBOX_NPC
	end

@ The east door leads to Route 22 and VIRIDIAN CITY: shut until the Reclamation is won (ADR 0011).
VictoryRoadGate_EventScript_EastOfficer::
	msgbox VictoryRoadGate_Text_EastDoorClosed, MSGBOX_NPC
	end

VictoryRoadGate_EventScript_EastOfficerStops::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	msgbox VictoryRoadGate_Text_EastDoorClosed
	applymovement LOCALID_PLAYER, VictoryRoadGate_Movement_BackWest
	waitmovement 0
	releaseall
	end

VictoryRoadGate_Movement_BackWest:
	walk_left
	step_end

VictoryRoadGate_EventScript_WestOfficer::
	msgbox VictoryRoadGate_Text_WestDoorClosed, MSGBOX_NPC
	end

VictoryRoadGate_EventScript_WestOfficerStops::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	msgbox VictoryRoadGate_Text_WestDoorClosed
	applymovement LOCALID_PLAYER, VictoryRoadGate_Movement_BackEast
	waitmovement 0
	releaseall
	end

VictoryRoadGate_Movement_BackEast:
	walk_right
	step_end
