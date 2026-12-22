SaffronCity_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SaffronCity_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SaffronCity_OnFrame
	.byte 0

SaffronCity_OnTransition::
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	call_if_ge VAR_MASTERS_LEAGUE, 2, SaffronCity_EventScript_ReadyMay
	call_if_eq VAR_MASTERS_RIVAL_PLACE, MASTERS_PLACE_SAFFRON, SaffronCity_EventScript_GoldWaits
	setworldmapflag FLAG_WORLD_MAP_SAFFRON_CITY
	call_if_unset FLAG_RESCUED_MR_FUJI, SaffronCity_EventScript_MoveDoorGuardGrunt
	end

SaffronCity_EventScript_MoveDoorGuardGrunt::
	setobjectxyperm LOCALID_SAFFRON_DOOR_GUARD_GRUNT, 33, 31
	return

SaffronCity_EventScript_RocketGrunt1::
	msgbox SaffronCity_Text_WhatDoYouWantGetLost, MSGBOX_NPC
	end

SaffronCity_EventScript_RocketGrunt2::
	msgbox SaffronCity_Text_BossTakeTownForTeamRocket, MSGBOX_NPC
	end

SaffronCity_EventScript_RocketGrunt3::
	msgbox SaffronCity_Text_DontGetDefiantOrIllHurtYou, MSGBOX_NPC
	end

SaffronCity_EventScript_RocketGrunt4::
	msgbox SaffronCity_Text_SaffronBelongsToTeamRocket, MSGBOX_NPC
	end

SaffronCity_EventScript_RocketGrunt5::
	msgbox SaffronCity_Text_CriminalLifeMakesMeFeelAlive, MSGBOX_NPC
	end

SaffronCity_EventScript_RocketGrunt6::
	msgbox SaffronCity_Text_WatchWhereYoureWalking, MSGBOX_NPC
	end

SaffronCity_EventScript_RocketGrunt7::
	msgbox SaffronCity_Text_WeCanExploitMonsAroundWorld, MSGBOX_NPC
	end

SaffronCity_EventScript_DoorGuardGrunt::
	lock
	goto_if_set FLAG_RESCUED_MR_FUJI, SaffronCity_EventScript_DoorGuardAsleep
	applymovement LOCALID_SAFFRON_DOOR_GUARD_GRUNT, Common_Movement_FacePlayer
	waitmovement 0
	msgbox SaffronCity_Text_ImASecurityGuard
	release
	end

SaffronCity_EventScript_DoorGuardAsleep::
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox SaffronCity_Text_HesTakingASnooze
	release
	end

SaffronCity_EventScript_WorkerM::
	msgbox SaffronCity_Text_YouBeatTeamRocket, MSGBOX_NPC
	end

SaffronCity_EventScript_Youngster::
	msgbox SaffronCity_Text_SafeToGoOutAgain, MSGBOX_NPC
	end

SaffronCity_EventScript_Lass::
	msgbox SaffronCity_Text_PeopleComingBackToSaffron, MSGBOX_NPC
	end

SaffronCity_EventScript_Boy::
	msgbox SaffronCity_Text_FlewHereOnPidgeot, MSGBOX_NPC
	end

SaffronCity_EventScript_Pidgeot::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_PIDGEOT, CRY_MODE_NORMAL
	msgbox SaffronCity_Text_Pidgeot
	waitmoncry
	release
	end

SaffronCity_EventScript_Man::
	msgbox SaffronCity_Text_SawRocketBossEscaping, MSGBOX_NPC
	end

SaffronCity_EventScript_CitySign::
	msgbox SaffronCity_Text_CitySign, MSGBOX_SIGN
	end

SaffronCity_EventScript_DojoSign::
	msgbox SaffronCity_Text_FightingDojo, MSGBOX_SIGN
	end

SaffronCity_EventScript_GymSign::
	lockall
	famechecker FAMECHECKER_SABRINA, 0
	msgbox SaffronCity_Text_GymSign
	releaseall
	end

SaffronCity_EventScript_TrainerTips1::
	msgbox SaffronCity_Text_FullHealCuresStatus, MSGBOX_SIGN
	end

SaffronCity_EventScript_TrainerTips2::
	msgbox SaffronCity_Text_GreatBallImprovedCatchRate, MSGBOX_SIGN
	end

SaffronCity_EventScript_SilphCoSign::
	msgbox SaffronCity_Text_SilphCoSign, MSGBOX_SIGN
	end

SaffronCity_EventScript_MrPsychicsHouseSign::
	msgbox SaffronCity_Text_MrPsychicsHouse, MSGBOX_SIGN
	end

SaffronCity_EventScript_SilphProductSign::
	msgbox SaffronCity_Text_SilphsLatestProduct, MSGBOX_SIGN
	end

SaffronCity_EventScript_TrainerFanClubSign::
	msgbox SaffronCity_Text_TrainerFanClubSign, MSGBOX_SIGN
	end

@ Pokémon Reclamation: the Magnet Train station (tools/reclamation.py gen magnet_train gives the north-west house its door)
SaffronCity_EventScript_StationSign::
	msgbox SaffronCity_Text_StationSign, MSGBOX_SIGN
	end

SaffronCity_OnFrame::
	map_script_2 VAR_TEMP_2, 1, SaffronCity_EventScript_GoldMeetsPlayer
	.2byte 0

@ Pokémon Reclamation: GOLD waits by the GYM (data/scripts/masters_league.inc); coming out of its door starts his scene.
SaffronCity_EventScript_GoldWaits::
	clearflag FLAG_TEMP_2
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_ne VAR_0x8004, 46, EventScript_Return
	goto_if_ne VAR_0x8005, 12, EventScript_Return
	setvar VAR_TEMP_2, 1
	return

SaffronCity_EventScript_GoldMeetsPlayer::
	setvar VAR_TEMP_3, LOCALID_SAFFRON_GOLD
	goto MastersLeague_EventScript_GoldMeetsPlayer

@ Pokémon Reclamation, the Masters League: until she is beaten, MAY comes out of the GYM as the player walks up to it.
SaffronCity_EventScript_ReadyMay::
	goto_if_defeated TRAINER_MAY_MASTERS_BULBASAUR, EventScript_Return
	goto_if_defeated TRAINER_MAY_MASTERS_SQUIRTLE, EventScript_Return
	goto_if_defeated TRAINER_MAY_MASTERS_CHARMANDER, EventScript_Return
	setvar VAR_TEMP_4, 1
	return

SaffronCity_EventScript_MayLeft::
	lockall
	call SaffronCity_EventScript_MayComesOut
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SAFFRON_MAY, SaffronCity_Movement_MayToLeft
	goto SaffronCity_EventScript_MayBattle

SaffronCity_EventScript_MayMiddle::
	lockall
	call SaffronCity_EventScript_MayComesOut
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SAFFRON_MAY, SaffronCity_Movement_MayToMiddle
	goto SaffronCity_EventScript_MayBattle

SaffronCity_EventScript_MayRight::
	lockall
	call SaffronCity_EventScript_MayComesOut
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SAFFRON_MAY, SaffronCity_Movement_MayToRight
	goto SaffronCity_EventScript_MayBattle

SaffronCity_EventScript_MaySide::
	lockall
	call SaffronCity_EventScript_MayComesOut
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_SAFFRON_MAY, SaffronCity_Movement_MayToSide
	goto SaffronCity_EventScript_MayBattle

SaffronCity_EventScript_MayComesOut::
	setvar VAR_TEMP_4, 2
	textcolor NPC_TEXT_COLOR_FEMALE
	opendoor 46, 12
	waitdooranim
	clearflag FLAG_TEMP_3
	addobject LOCALID_SAFFRON_MAY
	applymovement LOCALID_SAFFRON_MAY, SaffronCity_Movement_MayOut
	waitmovement 0
	closedoor 46, 12
	waitdooranim
	msgbox SaffronCity_Text_MaySix
	closemessage
	playse SE_PIN
	applymovement LOCALID_SAFFRON_MAY, Common_Movement_ExclamationMark
	waitmovement 0
	return

SaffronCity_EventScript_MayBattle::
	waitmovement 0
	msgbox SaffronCity_Text_MayIntro
	call_if_eq VAR_STARTER_MON, 0, SaffronCity_EventScript_MayBulbasaur
	call_if_eq VAR_STARTER_MON, 1, SaffronCity_EventScript_MaySquirtle
	call_if_eq VAR_STARTER_MON, 2, SaffronCity_EventScript_MayCharmander
	msgbox SaffronCity_Text_MayAfter
	closemessage
	call EventScript_OutOfCenterPartyHeal
	msgbox SaffronCity_Text_MayLeaves
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_SAFFRON_MAY
	fadescreen FADE_FROM_BLACK
	releaseall
	end

SaffronCity_EventScript_MayBulbasaur::
	trainerbattle_no_intro TRAINER_MAY_MASTERS_BULBASAUR, SaffronCity_Text_MayDefeat
	return

SaffronCity_EventScript_MaySquirtle::
	trainerbattle_no_intro TRAINER_MAY_MASTERS_SQUIRTLE, SaffronCity_Text_MayDefeat
	return

SaffronCity_EventScript_MayCharmander::
	trainerbattle_no_intro TRAINER_MAY_MASTERS_CHARMANDER, SaffronCity_Text_MayDefeat
	return

SaffronCity_Movement_MayOut::
	walk_down
	step_end

SaffronCity_Movement_MayToLeft::
	walk_down
	walk_left
	walk_in_place_faster_down
	step_end

SaffronCity_Movement_MayToMiddle::
	walk_down
	step_end

SaffronCity_Movement_MayToRight::
	walk_down
	walk_right
	walk_in_place_faster_down
	step_end

SaffronCity_Movement_MayToSide::
	walk_left
	step_end
