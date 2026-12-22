TinTower_Roof_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TinTower_Roof_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, TinTower_Roof_OnResume
	.byte 0

@ Pokémon Reclamation (the project owner, 2026-12-16): HO-OH, level 70, after the Reclamation. Only a player
@ with the RAINBOW WING gets up here (TinTower_1F). It shares FireRed's flags with Navel Rock's HO-OH,
@ so there is only ever one: FLAG_FOUGHT_HO_OH once caught, FLAG_HO_OH_FLEW_AWAY when knocked out,
@ which a win at either LEAGUE clears (EventScript_ResetLegendaries).
TinTower_Roof_OnTransition::
	setvar VAR_TEMP_1, 1
	setflag FLAG_HIDE_HO_OH
	goto_if_set FLAG_FOUGHT_HO_OH, TinTower_Roof_EventScript_End
	goto_if_set FLAG_HO_OH_FLEW_AWAY, TinTower_Roof_EventScript_End
	setvar VAR_TEMP_1, 0
	clearflag FLAG_HIDE_HO_OH
	end

TinTower_Roof_EventScript_End::
	end

TinTower_Roof_OnResume::
	call_if_set FLAG_SYS_SPECIAL_WILD_BATTLE, TinTower_Roof_EventScript_TryRemoveHoOh
	end

TinTower_Roof_EventScript_TryRemoveHoOh::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, EventScript_Return
	removeobject LOCALID_TIN_TOWER_HO_OH
	return

@ The ridge is two cells wide: HO-OH, waiting out of sight above, comes down on the player's side.
TinTower_Roof_EventScript_HoOhWest::
	lockall
	setobjectxy LOCALID_TIN_TOWER_HO_OH, 8, 2
	goto TinTower_Roof_EventScript_HoOh
	end

TinTower_Roof_EventScript_HoOhEast::
	lockall
	goto TinTower_Roof_EventScript_HoOh
	end

@ After FireRed's scene on Navel Rock.
TinTower_Roof_EventScript_HoOh::
	setvar VAR_TEMP_1, 1
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	special SpawnCameraObject
	setvar VAR_0x8004, 3  @ Num loops
	setvar VAR_0x8005, 35 @ Delay
	special LoopWingFlapSound
	applymovement LOCALID_TIN_TOWER_HO_OH, TinTower_Roof_Movement_HoOhAppear
	applymovement LOCALID_CAMERA, TinTower_Roof_Movement_CameraPanUp
	waitmovement 0
	delay 50
	waitse
	playmoncry SPECIES_HO_OH, CRY_MODE_ENCOUNTER
	message TinTower_Roof_Text_HoOh
	waitmessage
	waitmoncry
	delay 40
	closemessage
	setvar VAR_0x8004, 3  @ Num loops
	setvar VAR_0x8005, 35 @ Delay
	special LoopWingFlapSound
	applymovement LOCALID_CAMERA, TinTower_Roof_Movement_CameraPanDown
	applymovement LOCALID_TIN_TOWER_HO_OH, TinTower_Roof_Movement_HoOhApproach
	waitmovement 0
	special RemoveCameraObject
	seteventmon SPECIES_HO_OH, 70, ITEM_SACRED_ASH
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	special StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	setvar VAR_LAST_TALKED, LOCALID_TIN_TOWER_HO_OH
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, TinTower_Roof_EventScript_DefeatedHoOh
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, TinTower_Roof_EventScript_RanFromHoOh
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, TinTower_Roof_EventScript_RanFromHoOh
	setflag FLAG_FOUGHT_HO_OH
	releaseall
	end

TinTower_Roof_EventScript_DefeatedHoOh::
	setflag FLAG_HO_OH_FLEW_AWAY
	setvar VAR_0x8004, SPECIES_HO_OH
	goto EventScript_MonFlewAway
	end

@ Run from, it is back the next time the player climbs up.
TinTower_Roof_EventScript_RanFromHoOh::
	setvar VAR_0x8004, SPECIES_HO_OH
	goto EventScript_MonFlewAway
	end

TinTower_Roof_Movement_CameraPanUp::
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

TinTower_Roof_Movement_CameraPanDown::
	delay_16
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

TinTower_Roof_Movement_HoOhAppear::
	delay_16
	delay_16
	walk_in_place_down
	walk_in_place_down
	walk_in_place_down
	walk_in_place_down
	step_end

TinTower_Roof_Movement_HoOhApproach::
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_in_place_down
	delay_16
	delay_16
	step_end
