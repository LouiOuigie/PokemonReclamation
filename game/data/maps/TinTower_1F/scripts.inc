TinTower_1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, TinTower_1F_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, TinTower_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, TinTower_1F_OnResume
	map_script MAP_SCRIPT_ON_FRAME_TABLE, TinTower_1F_OnFrame
	.byte 0

@ Pokémon Reclamation: the end of Crystal's Suicune story. The first time the player walks in (the WISE TRIO
@ let them through once they carry the CLEAR BELL), RAIKOU and ENTEI look in and run off (each only
@ while it still roams), then SUICUNE tests the player: a battle, level 50 (the project owner).
@ Afterwards EUSINE comes in. Run from, SUICUNE stays to be battled again (as Lugia); caught or
@ beaten it is gone and its sightings end. The ladder up appears, as Crystal's stairs do, once the
@ player has the RAINBOW WING, which PROF. OAK gives after the Reclamation.
TinTower_1F_OnLoad::
	call_if_set FLAG_RECEIVED_RAINBOW_WING, TinTower_1F_EventScript_DrawLadder
	end

TinTower_1F_EventScript_DrawLadder::
	setmetatile 10, 2, 0x2EF, 0     @ TOWER_LADDER (tools/gen/common.py)
	return

TinTower_1F_OnTransition::
	setflag FLAG_TEMP_1     @ SUICUNE
	setflag FLAG_TEMP_2     @ RAIKOU
	setflag FLAG_TEMP_3     @ ENTEI
	setflag FLAG_TEMP_4     @ EUSINE
	setflag FLAG_TEMP_5     @ the sages, here once the scene has played
	call_if_unset FLAG_FOUGHT_SUICUNE, TinTower_1F_EventScript_ShowSuicune
	goto_if_eq VAR_MAP_SCENE_TIN_TOWER_1F, 0, TinTower_1F_EventScript_ShowBeasts
	clearflag FLAG_TEMP_5
	call TinTower_1F_EventScript_SuicuneStays     @ setobjectxyperm lasts one visit
	end

TinTower_1F_EventScript_ShowSuicune::
	clearflag FLAG_TEMP_1
	return

TinTower_1F_EventScript_ShowBeasts::
	setvar VAR_0x8004, 0    @ ROAMER_RAIKOU (roamer.h)
	specialvar VAR_RESULT, IsRoamerActive
	call_if_eq VAR_RESULT, TRUE, TinTower_1F_EventScript_ShowRaikou
	setvar VAR_0x8004, 1    @ ROAMER_ENTEI
	specialvar VAR_RESULT, IsRoamerActive
	call_if_eq VAR_RESULT, TRUE, TinTower_1F_EventScript_ShowEntei
	end

TinTower_1F_EventScript_ShowRaikou::
	clearflag FLAG_TEMP_2
	return

TinTower_1F_EventScript_ShowEntei::
	clearflag FLAG_TEMP_3
	return

TinTower_1F_OnResume::
	call_if_set FLAG_SYS_SPECIAL_WILD_BATTLE, TinTower_1F_EventScript_TryRemoveSuicune
	end

TinTower_1F_EventScript_TryRemoveSuicune::
	goto_if_unset FLAG_FOUGHT_SUICUNE, EventScript_Return
	removeobject LOCALID_TIN_TOWER_SUICUNE
	return

TinTower_1F_OnFrame::
	map_script_2 VAR_MAP_SCENE_TIN_TOWER_1F, 0, TinTower_1F_EventScript_Scene
	.2byte 0

TinTower_1F_EventScript_Scene::
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, TinTower_1F_Movement_PlayerEnters
	waitmovement 0
	delay 15
	setvar VAR_0x8004, 0    @ ROAMER_RAIKOU (roamer.h)
	specialvar VAR_RESULT, IsRoamerActive
	call_if_eq VAR_RESULT, TRUE, TinTower_1F_EventScript_RaikouLooksIn
	setvar VAR_0x8004, 1    @ ROAMER_ENTEI
	specialvar VAR_RESULT, IsRoamerActive
	call_if_eq VAR_RESULT, TRUE, TinTower_1F_EventScript_EnteiLooksIn
	applymovement OBJ_EVENT_ID_PLAYER, TinTower_1F_Movement_FaceUp
	waitmovement 0
	delay 10
	applymovement OBJ_EVENT_ID_PLAYER, TinTower_1F_Movement_PlayerBacksUp
	waitmovement 0
	playse SE_WARP_OUT
	applymovement LOCALID_TIN_TOWER_SUICUNE, TinTower_1F_Movement_BeastApproaches
	waitmovement 0
	call TinTower_1F_EventScript_SuicuneBattle
	setvar VAR_MAP_SCENE_TIN_TOWER_1F, 1    @ after the battle, as Crystal: lost, the scene plays again
	delay 20
	call TinTower_1F_EventScript_EusineArrives
	releaseall
	end

TinTower_1F_EventScript_RaikouLooksIn::
	applymovement LOCALID_TIN_TOWER_RAIKOU, TinTower_1F_Movement_BeastApproaches
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, TinTower_1F_Movement_FaceLeft
	waitmovement 0
	playmoncry SPECIES_RAIKOU, CRY_MODE_NORMAL
	waitmoncry
	delay 10
	playse SE_WARP_OUT
	applymovement LOCALID_TIN_TOWER_RAIKOU, TinTower_1F_Movement_RaikouLeaves
	waitmovement 0
	removeobject LOCALID_TIN_TOWER_RAIKOU
	playse SE_EXIT
	waitse
	return

TinTower_1F_EventScript_EnteiLooksIn::
	applymovement LOCALID_TIN_TOWER_ENTEI, TinTower_1F_Movement_BeastApproaches
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, TinTower_1F_Movement_FaceRight
	waitmovement 0
	playmoncry SPECIES_ENTEI, CRY_MODE_NORMAL
	waitmoncry
	delay 10
	playse SE_WARP_OUT
	applymovement LOCALID_TIN_TOWER_ENTEI, TinTower_1F_Movement_EnteiLeaves
	waitmovement 0
	removeobject LOCALID_TIN_TOWER_ENTEI
	playse SE_EXIT
	waitse
	return

@ Talking to SUICUNE when the player ran from it before.
TinTower_1F_EventScript_Suicune::
	lock
	faceplayer
	call TinTower_1F_EventScript_SuicuneBattle
	release
	end

TinTower_1F_EventScript_SuicuneBattle::
	waitse
	playmoncry SPECIES_SUICUNE, CRY_MODE_ENCOUNTER
	waitmoncry
	delay 20
	seteventmon SPECIES_SUICUNE, 50
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	special StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, TinTower_1F_EventScript_SuicuneStays
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, TinTower_1F_EventScript_SuicuneStays
	setflag FLAG_FOUGHT_SUICUNE
	removeobject LOCALID_TIN_TOWER_SUICUNE
	@ Its sightings end: Cianwood, Route 42 and Route 36 (their scene vars past every sighting)
	setflag FLAG_HIDE_CIANWOOD_CITY_SUICUNE
	setvar VAR_MAP_SCENE_CIANWOOD_CITY, 1
	setvar VAR_MAP_SCENE_ROUTE42, 2
	return

@ It waits at the dais's front edge, where the player can reach it.
TinTower_1F_EventScript_SuicuneStays::
	setobjectxyperm LOCALID_TIN_TOWER_SUICUNE, 9, 10
	return

TinTower_1F_EventScript_EusineArrives::
	applymovement OBJ_EVENT_ID_PLAYER, TinTower_1F_Movement_FaceDown
	waitmovement 0
	playse SE_EXIT
	clearflag FLAG_TEMP_4
	addobject LOCALID_TIN_TOWER_EUSINE
	applymovement LOCALID_TIN_TOWER_EUSINE, TinTower_1F_Movement_EusineEnters
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, TinTower_1F_Movement_FaceRight
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox TinTower_1F_Text_Eusine
	closemessage
	applymovement LOCALID_TIN_TOWER_EUSINE, TinTower_1F_Movement_EusineLeaves
	waitmovement 0
	playse SE_EXIT
	removeobject LOCALID_TIN_TOWER_EUSINE
	setflag FLAG_TEMP_4
	return

TinTower_1F_EventScript_Eusine::
	msgbox TinTower_1F_Text_Eusine, MSGBOX_NPC
	end

@ The WISE TRIO, here since SUICUNE's test. After the Masters League's summit each wants another battle
@ (TryBringBackJohtoTrainers); beaten, they talk as before.
TinTower_1F_EventScript_Sage1::
	goto_if_eq VAR_MASTERS_JOHTO, 0, TinTower_1F_EventScript_Sage1Talks
	trainerbattle_single TRAINER_SAGE_GAKU, TinTower_1F_Text_GakuAgain, EcruteakCity_WiseTriosRoom_Text_SageGakuBeaten
TinTower_1F_EventScript_Sage1Talks::
	goto_if_set FLAG_RECEIVED_RAINBOW_WING, TinTower_1F_EventScript_Sage1Wing
	msgbox TinTower_1F_Text_Sage1, MSGBOX_NPC
	end

TinTower_1F_EventScript_Sage2::
	goto_if_eq VAR_MASTERS_JOHTO, 0, TinTower_1F_EventScript_Sage2Talks
	trainerbattle_single TRAINER_SAGE_MASA, TinTower_1F_Text_MasaAgain, EcruteakCity_WiseTriosRoom_Text_SageMasaBeaten
TinTower_1F_EventScript_Sage2Talks::
	goto_if_set FLAG_RECEIVED_RAINBOW_WING, TinTower_1F_EventScript_Sage2Wing
	msgbox TinTower_1F_Text_Sage2, MSGBOX_NPC
	end

@ With the RAINBOW WING. The first sage has more to say to a player who has caught all three beasts
@ (Crystal asks for them before it gives the WING; here they are not needed).
TinTower_1F_EventScript_Sage1Wing::
	lock
	faceplayer
	specialvar VAR_RESULT, HasCaughtLegendaryBeasts
	goto_if_eq VAR_RESULT, TRUE, TinTower_1F_EventScript_Sage1Beasts
	msgbox TinTower_1F_Text_Sage1Wing
	release
	end

TinTower_1F_EventScript_Sage1Beasts::
	msgbox TinTower_1F_Text_Sage1Beasts
	release
	end

TinTower_1F_EventScript_Sage2Wing::
	msgbox TinTower_1F_Text_Sage2Wing, MSGBOX_NPC
	end

TinTower_1F_EventScript_Sage3Wing::
	msgbox TinTower_1F_Text_Sage3Wing, MSGBOX_NPC
	end

TinTower_1F_EventScript_Sage3::
	goto_if_eq VAR_MASTERS_JOHTO, 0, TinTower_1F_EventScript_Sage3Talks
	trainerbattle_single TRAINER_SAGE_KOJI, TinTower_1F_Text_KojiAgain, EcruteakCity_WiseTriosRoom_Text_SageKojiBeaten
TinTower_1F_EventScript_Sage3Talks::
	goto_if_set FLAG_RECEIVED_RAINBOW_WING, TinTower_1F_EventScript_Sage3Wing
	msgbox TinTower_1F_Text_Sage3, MSGBOX_NPC
	end

@ Crystal's movements: the player walks in slowly four steps; a beast jumps forward one step, then
@ bounds away past the player and out.
TinTower_1F_Movement_PlayerEnters::
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	step_end

TinTower_1F_Movement_BeastApproaches::
	jump_down
	step_end

TinTower_1F_Movement_RaikouLeaves::
	jump_down
	jump_right
	jump_down
	step_end

TinTower_1F_Movement_EnteiLeaves::
	jump_down
	jump_left
	jump_down
	step_end

TinTower_1F_Movement_PlayerBacksUp::
	lock_facing_direction
	walk_fast_down
	unlock_facing_direction
	step_end

TinTower_1F_Movement_EusineEnters::
	walk_up
	walk_up
	walk_up
	face_left
	step_end

TinTower_1F_Movement_EusineLeaves::
	walk_down
	walk_down
	walk_down
	step_end

TinTower_1F_Movement_FaceUp::
	face_up
	step_end

TinTower_1F_Movement_FaceDown::
	face_down
	step_end

TinTower_1F_Movement_FaceLeft::
	face_left
	step_end

TinTower_1F_Movement_FaceRight::
	face_right
	step_end
