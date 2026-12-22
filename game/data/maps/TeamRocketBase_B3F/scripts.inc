TeamRocketBase_B3F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TeamRocketBase_B3F_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, TeamRocketBase_B3F_OnLoad
	map_script MAP_SCRIPT_ON_FRAME_TABLE, TeamRocketBase_B3F_OnFrame
	.byte 0

@ Lance waits only for the password scene; Silver appears only in his; the executive stands at
@ his desk until beaten.
TeamRocketBase_B3F_OnTransition::
	setflag FLAG_HIDE_TEAM_ROCKET_BASE_SILVER
	setflag FLAG_HIDE_TEAM_ROCKET_BASE_B3F_LANCE
	call_if_eq VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F, 0, TeamRocketBase_B3F_EventScript_ShowLance
	@ the Reclamation: MAX is at GIOVANNI's desk once LANCE has said so; GIOVANNI is added by the scene
	setflag FLAG_HIDE_RECLAMATION_GIOVANNI
	setflag FLAG_HIDE_RECLAMATION_MAX
	call_if_eq VAR_RECLAMATION_SCENE, 2, TeamRocketBase_B3F_EventScript_ShowMax
	end

TeamRocketBase_B3F_EventScript_ShowMax::
	clearflag FLAG_HIDE_RECLAMATION_MAX
	return

TeamRocketBase_B3F_EventScript_ShowLance::
	clearflag FLAG_HIDE_TEAM_ROCKET_BASE_B3F_LANCE
	return

TeamRocketBase_B3F_OnLoad::
	call_if_set FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE, TeamRocketBase_B3F_EventScript_OpenDoor
	end

TeamRocketBase_B3F_EventScript_OpenDoor::
	setmetatile 10, 8, 0x281, FALSE
	setmetatile 11, 8, 0x281, FALSE
	setmetatile 10, 9, 0x281, FALSE
	setmetatile 11, 9, 0x281, FALSE
	return

TeamRocketBase_B3F_OnFrame::
	map_script_2 VAR_TEMP_0, 0, TeamRocketBase_B3F_EventScript_LancePasswordsCheck
	.2byte 0

TeamRocketBase_B3F_EventScript_GruntF5::
	trainerbattle_single TRAINER_ROCKET_GRUNTF_5, TeamRocketBase_B3F_Text_GruntF5Seen, TeamRocketBase_B3F_Text_GruntF5Beaten
	msgbox TeamRocketBase_B3F_Text_GruntF5After, MSGBOX_AUTOCLOSE
	setflag FLAG_LEARNED_SLOWPOKETAIL
	end

TeamRocketBase_B3F_EventScript_GruntM28::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_28, TeamRocketBase_B3F_Text_GruntM28Seen, TeamRocketBase_B3F_Text_GruntM28Beaten
	msgbox TeamRocketBase_B3F_Text_GruntM28After, MSGBOX_AUTOCLOSE
	setflag FLAG_LEARNED_RATICATE_TAIL
	end

TeamRocketBase_B3F_EventScript_Ross::
	trainerbattle_single TRAINER_SCIENTIST_ROSS, TeamRocketBase_B3F_Text_RossSeen, TeamRocketBase_B3F_Text_RossBeaten
	msgbox TeamRocketBase_B3F_Text_RossAfter, MSGBOX_AUTOCLOSE
	end

TeamRocketBase_B3F_EventScript_Mitch::
	trainerbattle_single TRAINER_SCIENTIST_MITCH, TeamRocketBase_B3F_Text_MitchSeen, TeamRocketBase_B3F_Text_MitchBeaten
	msgbox TeamRocketBase_B3F_Text_MitchAfter, MSGBOX_AUTOCLOSE
	end

TeamRocketBase_B3F_EventScript_Rocket::
	msgbox TeamRocketBase_B3F_Text_Rocket, MSGBOX_NPC
	end

@ ---- Lance and the passwords: only when the player comes down the stairs beside him (27,14). ----
TeamRocketBase_B3F_EventScript_LancePasswords::
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_ne VAR_0x8004, 27, TeamRocketBase_B3F_EventScript_LancePasswordsNotHere
	goto_if_ne VAR_0x8005, 14, TeamRocketBase_B3F_EventScript_LancePasswordsNotHere
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	delay 20
	applymovement LOCALID_ROCKET_BASE_B3F_LANCE, TeamRocketBase_B3F_EventScript_LancePasswords_Movement_LanceToPlayer
	waitmovement 0
TeamRocketBase_B3F_EventScript_LancePasswordsSpeech::
	msgbox TeamRocketBase_B3F_Text_LancePasswords
	closemessage
	applymovement LOCALID_ROCKET_BASE_B3F_LANCE, TeamRocketBase_B3F_EventScript_LancePasswords_Movement_LanceLeaves
	waitmovement 0
	removeobject LOCALID_ROCKET_BASE_B3F_LANCE
	setflag FLAG_HIDE_TEAM_ROCKET_BASE_B3F_LANCE
	setvar VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F, 1
	releaseall
	end

@ Come down another way: Lance waits; talking to him tells the passwords too.
TeamRocketBase_B3F_EventScript_LancePasswordsNotHere::
	end

TeamRocketBase_B3F_EventScript_LancePasswordsTalk::
	lockall
	faceplayer
	goto TeamRocketBase_B3F_EventScript_LancePasswordsSpeech

TeamRocketBase_B3F_EventScript_LancePasswords_Movement_LanceToPlayer::
	walk_right
	step_end

TeamRocketBase_B3F_EventScript_LancePasswords_Movement_LanceLeaves::
	walk_down
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

TeamRocketBase_B3F_EventScript_LancePasswordsCheck::
	setvar VAR_TEMP_0, 1
	goto_if_eq VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F, 0, TeamRocketBase_B3F_EventScript_LancePasswords
	end

@ ---- Silver: he only talks (no battle here), shoves the player aside and goes. ----
TeamRocketBase_B3F_EventScript_Silver::
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	fadeoutbgm 0
	clearflag FLAG_HIDE_TEAM_ROCKET_BASE_SILVER
	addobject LOCALID_ROCKET_BASE_B3F_SILVER
	applymovement LOCALID_ROCKET_BASE_B3F_SILVER, TeamRocketBase_B3F_EventScript_Silver_Movement_Enter
	waitmovement 0
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	msgbox TeamRocketBase_B3F_Text_Silver
	closemessage
	playse SE_M_DOUBLE_SLAP
	applymovement OBJ_EVENT_ID_PLAYER, TeamRocketBase_B3F_EventScript_Silver_Movement_Shoved
	waitmovement 0
	applymovement LOCALID_ROCKET_BASE_B3F_SILVER, TeamRocketBase_B3F_EventScript_Silver_Movement_Leave
	waitmovement 0
	removeobject LOCALID_ROCKET_BASE_B3F_SILVER
	setflag FLAG_HIDE_TEAM_ROCKET_BASE_SILVER
	setvar VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F, 2
	fadedefaultbgm
	releaseall
	end

TeamRocketBase_B3F_EventScript_Silver_Movement_Enter::
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_right
	walk_right
	walk_right
	step_end

TeamRocketBase_B3F_EventScript_Silver_Movement_Shoved::
	lock_facing_direction
	walk_fast_right
	unlock_facing_direction
	step_end

TeamRocketBase_B3F_EventScript_Silver_Movement_Leave::
	walk_left
	walk_left
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

TeamRocketBase_B3F_EventScript_BossLeft::
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, TeamRocketBase_B3F_EventScript_Boss_Movement_PlayerLeft
	waitmovement 0
	goto TeamRocketBase_B3F_EventScript_Boss

TeamRocketBase_B3F_EventScript_BossRight::
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, TeamRocketBase_B3F_EventScript_Boss_Movement_PlayerRight
	waitmovement 0
TeamRocketBase_B3F_EventScript_Boss::
	delay 30
	playse SE_PIN
	applymovement LOCALID_ROCKET_BASE_B3F_EXECUTIVE, Common_Movement_ExclamationMark
	waitmovement 0
	playbgm MUS_ENCOUNTER_ROCKET, 0
	applymovement LOCALID_ROCKET_BASE_B3F_EXECUTIVE, Common_Movement_FaceDown
	waitmovement 0
	msgbox TeamRocketBase_B3F_Text_BossBefore
	closemessage
	applymovement LOCALID_ROCKET_BASE_B3F_EXECUTIVE, TeamRocketBase_B3F_EventScript_Boss_Movement_ExecutiveSteps
	waitmovement 0
	trainerbattle_no_intro TRAINER_ROCKET_EXECUTIVE_HIDEOUT_M, TeamRocketBase_B3F_Text_BossBeaten
	msgbox TeamRocketBase_B3F_Text_BossAfter
	closemessage
	applymovement LOCALID_ROCKET_BASE_B3F_EXECUTIVE, TeamRocketBase_B3F_EventScript_Boss_Movement_ExecutiveHitsTable
	waitmovement 0
	playse SE_M_MEGA_KICK
	applymovement LOCALID_ROCKET_BASE_B3F_EXECUTIVE, TeamRocketBase_B3F_EventScript_Boss_Movement_ExecutiveLeaves
	waitmovement 0
	removeobject LOCALID_ROCKET_BASE_B3F_EXECUTIVE
	setflag FLAG_HIDE_TEAM_ROCKET_BASE_B3F_EXECUTIVE
	setvar VAR_MAP_SCENE_TEAM_ROCKET_BASE_B3F, 3
	fadedefaultbgm
	releaseall
	end

TeamRocketBase_B3F_EventScript_Boss_Movement_PlayerLeft::
	walk_up
	walk_up
	walk_up
	walk_left
	walk_left
	face_up
	step_end

TeamRocketBase_B3F_EventScript_Boss_Movement_PlayerRight::
	walk_up
	walk_up
	walk_left
	walk_up
	walk_left
	walk_left
	face_up
	step_end

TeamRocketBase_B3F_EventScript_Boss_Movement_ExecutiveSteps::
	walk_down
	step_end

TeamRocketBase_B3F_EventScript_Boss_Movement_ExecutiveHitsTable::
	walk_fast_right
	walk_fast_right
	step_end

TeamRocketBase_B3F_EventScript_Boss_Movement_ExecutiveLeaves::
	lock_facing_direction
	jump_left
	unlock_facing_direction
	delay_8
	delay_8
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_right
	walk_fast_down
	walk_fast_down
	step_end

TeamRocketBase_B3F_EventScript_Murkrow::
	lock
	playmoncry SPECIES_MURKROW, CRY_MODE_NORMAL
	msgbox TeamRocketBase_B3F_Text_Murkrow
	waitmoncry
	setflag FLAG_LEARNED_HAIL_GIOVANNI
	release
	end

TeamRocketBase_B3F_EventScript_LockedDoor::
	goto_if_set FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE, TeamRocketBase_B3F_EventScript_End
	lockall
	goto_if_unset FLAG_LEARNED_SLOWPOKETAIL, TeamRocketBase_B3F_EventScript_LockedDoorNoPassword
	goto_if_unset FLAG_LEARNED_RATICATE_TAIL, TeamRocketBase_B3F_EventScript_LockedDoorNoPassword
	msgbox TeamRocketBase_B3F_Text_OpenSesame
	playse SE_UNLOCK
	setmetatile 10, 8, 0x281, FALSE
	setmetatile 11, 8, 0x281, FALSE
	setmetatile 10, 9, 0x281, FALSE
	setmetatile 11, 9, 0x281, FALSE
	special DrawWholeMapView
	setflag FLAG_OPENED_DOOR_TO_GIOVANNIS_OFFICE
	waitse
	releaseall
	end

TeamRocketBase_B3F_EventScript_LockedDoorNoPassword::
	msgbox TeamRocketBase_B3F_Text_NeedsPassword
	releaseall
	end

TeamRocketBase_B3F_EventScript_End::
	end

TeamRocketBase_B3F_EventScript_Oath::
	msgbox TeamRocketBase_Text_Oath, MSGBOX_SIGN
	end

@ Pokémon Reclamation, the Reclamation (ADR 0006, ADR 0009): after the Johto League, MAX is in GIOVANNI's
@ office with the Stolen Party (TrainerUsesStolenParty; the ace last; the refusals). The player
@ walks in as they did on the hideout's executive. A loss costs nothing: the party is healed and
@ the player is put outside the office door to walk in again. After the win MAX still refuses to
@ give the team back; GIOVANNI walks into his own office and orders him to (the project owner's
@ story, 2026-12-09). Then the Lockout ends (TheftReturnEverything) and KANTO opens (ADR 0011).
TeamRocketBase_B3F_EventScript_ReclamationLeft::
	lockall
	applymovement LOCALID_PLAYER, TeamRocketBase_B3F_EventScript_Boss_Movement_PlayerLeft
	waitmovement 0
	goto TeamRocketBase_B3F_EventScript_Reclamation

TeamRocketBase_B3F_EventScript_ReclamationRight::
	lockall
	applymovement LOCALID_PLAYER, TeamRocketBase_B3F_EventScript_Boss_Movement_PlayerRight
	waitmovement 0
TeamRocketBase_B3F_EventScript_Reclamation::
	textcolor NPC_TEXT_COLOR_MALE
	msgbox TeamRocketBase_B3F_Text_MaxCallsGiovanni
	closemessage
	delay 30
	playse SE_PIN
	applymovement LOCALID_ROCKET_BASE_B3F_MAX, Common_Movement_ExclamationMark
	waitmovement 0
	playbgm MUS_ENCOUNTER_ROCKET, 0
	applymovement LOCALID_ROCKET_BASE_B3F_MAX, Common_Movement_FaceDown
	waitmovement 0
	msgbox TeamRocketBase_B3F_Text_MaxIntro
	closemessage
	applymovement LOCALID_ROCKET_BASE_B3F_MAX, TeamRocketBase_B3F_EventScript_Boss_Movement_ExecutiveSteps
	waitmovement 0
	trainerbattle_earlyrival TRAINER_EXECUTIVE_MAX_RECLAMATION, RIVAL_BATTLE_HEAL_AFTER, TeamRocketBase_B3F_Text_MaxDefeat, TeamRocketBase_B3F_Text_MaxVictory
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, TeamRocketBase_B3F_EventScript_MaxBeaten
	msgbox TeamRocketBase_B3F_Text_MaxAgain
	closemessage
	warp MAP_TEAM_ROCKET_BASE_B3F, 10, 10
	waitstate
	releaseall
	end

TeamRocketBase_B3F_EventScript_MaxBeaten::
	msgbox TeamRocketBase_B3F_Text_MaxRefuses
	closemessage
	fadeoutbgm 0
	playse SE_EXIT
	delay 40
	msgbox TeamRocketBase_B3F_Text_GiovanniVoice
	closemessage
	addobject LOCALID_ROCKET_BASE_B3F_GIOVANNI
	playse SE_PIN
	applymovement LOCALID_ROCKET_BASE_B3F_MAX, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_ROCKET_BASE_B3F_MAX, Common_Movement_FaceRight
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	applymovement LOCALID_ROCKET_BASE_B3F_GIOVANNI, TeamRocketBase_B3F_Movement_GiovanniEnters
	waitmovement 0
	msgbox TeamRocketBase_B3F_Text_MaxGreetsBoss
	msgbox TeamRocketBase_B3F_Text_GiovanniJudges
	msgbox TeamRocketBase_B3F_Text_MaxProtests
	msgbox TeamRocketBase_B3F_Text_GiovanniOrders
	closemessage
	delay 40
	applymovement LOCALID_ROCKET_BASE_B3F_MAX, Common_Movement_FaceDown
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox TeamRocketBase_B3F_Text_MaxObeys
	closemessage
	special TheftReturnEverything
	copyvar VAR_TEMP_5, VAR_RESULT
	copyvar VAR_TEMP_6, VAR_0x8004
	setflag FLAG_HIDE_KANTO_BLOCKERS
	setvar VAR_KANTO_OPEN, 1
	setvar VAR_RECLAMATION_SCENE, 3
	playfanfare MUS_OBTAIN_KEY_ITEM
	msgbox TeamRocketBase_B3F_Text_TeamBack
	waitfanfare
	msgbox TeamRocketBase_B3F_Text_SentToPC
	call_if_ne VAR_TEMP_6, 0, TeamRocketBase_B3F_EventScript_PCFull
	call_if_eq VAR_TEMP_5, TRUE, TeamRocketBase_B3F_EventScript_ItemsSentToPC
	msgbox TeamRocketBase_B3F_Text_MaxGivesUp
	closemessage
	applymovement LOCALID_ROCKET_BASE_B3F_MAX, TeamRocketBase_B3F_Movement_MaxLeaves
	waitmovement 0
	removeobject LOCALID_ROCKET_BASE_B3F_MAX
	setflag FLAG_HIDE_RECLAMATION_MAX
	applymovement LOCALID_ROCKET_BASE_B3F_GIOVANNI, TeamRocketBase_B3F_Movement_GiovanniToPlayer
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox TeamRocketBase_B3F_Text_GiovanniFarewell
	closemessage
	applymovement LOCALID_ROCKET_BASE_B3F_GIOVANNI, TeamRocketBase_B3F_Movement_GiovanniLeaves
	waitmovement 0
	removeobject LOCALID_ROCKET_BASE_B3F_GIOVANNI
	playse SE_EXIT
	fadedefaultbgm
	releaseall
	end

@ from the office door (10,8) to MAX's right (9,4)
TeamRocketBase_B3F_Movement_GiovanniEnters::
	walk_up
	walk_up
	walk_up
	walk_up
	walk_left
	step_end

@ MAX (8,4) goes round the player and out of the door
TeamRocketBase_B3F_Movement_MaxLeaves::
	walk_left
	walk_down
	walk_down
	walk_down
	walk_down
	walk_right
	walk_right
	walk_right
	walk_down
	walk_down
	step_end

@ to the player's right (9,5)
TeamRocketBase_B3F_Movement_GiovanniToPlayer::
	walk_down
	face_left
	step_end

TeamRocketBase_B3F_Movement_GiovanniLeaves::
	walk_right
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

@ The bag had no room for some of what came back (issue 112).
TeamRocketBase_B3F_EventScript_ItemsSentToPC::
	msgbox TeamRocketBase_B3F_Text_ItemsSentToPC
	return

@ The PC had no room for some of the Stolen Party (issue 113, TheftReturnLatecomers).
TeamRocketBase_B3F_EventScript_PCFull::
	msgbox TeamRocketBase_B3F_Text_PCFull
	return

@ Issue 67: a hint, for those who look, that the Stolen Party still knows its trainer.
TeamRocketBase_B3F_EventScript_ResearchNote::
	msgbox TeamRocketBase_B3F_Text_ResearchNote, MSGBOX_SIGN
	end
