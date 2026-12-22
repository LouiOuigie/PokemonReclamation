RadioTower_5F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, RadioTower_5F_OnTransition
	.byte 0

RadioTower_5F_OnTransition::
	call RadioTower_EventScript_HidePeople
	setflag FLAG_TEMP_5
	end

RadioTower_5F_EventScript_Director::
	msgbox RadioTower_5F_Text_Director, MSGBOX_NPC
	end

RadioTower_5F_EventScript_James::
	msgbox RadioTower_5F_Text_JamesAfter, MSGBOX_NPC
	end

RadioTower_5F_EventScript_JamesScene::
	lockall
	applymovement LOCALID_RADIO_TOWER_5F_JAMES, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	applymovement LOCALID_RADIO_TOWER_5F_JAMES, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox RadioTower_5F_Text_JamesBefore1
	closemessage
	applymovement LOCALID_RADIO_TOWER_5F_JAMES, RadioTower_5F_EventScript_JamesMovement_Approach
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	playbgm MUS_ENCOUNTER_ROCKET, 0
	msgbox RadioTower_5F_Text_JamesBefore2
	closemessage
	trainerbattle_no_intro TRAINER_ROCKET_EXECUTIVE_TOWER_JAMES, RadioTower_5F_Text_JamesWin
	msgbox RadioTower_5F_Text_JamesAfter
	giveitem ITEM_BASEMENT_KEY
	setvar VAR_MAP_SCENE_RADIO_TOWER_5F, 1
	releaseall
	end

RadioTower_5F_EventScript_JamesMovement_Approach::
	walk_left
	walk_up
	walk_up
	walk_up
	step_end

RadioTower_5F_EventScript_Jessie::
	trainerbattle_single TRAINER_ROCKET_EXECUTIVE_TOWER_JESSIE, RadioTower_5F_Text_JessieSeen, RadioTower_5F_Text_JessieBeaten
	msgbox RadioTower_5F_Text_JessieAfter, MSGBOX_AUTOCLOSE
	end

RadioTower_5F_EventScript_Max::
	msgbox RadioTower_5F_Text_MaxTalk, MSGBOX_NPC
	end

RadioTower_5F_EventScript_Ben::
	msgbox RadioTower_5F_Text_Ben, MSGBOX_NPC
	end

RadioTower_5F_EventScript_DirectorsOfficeSign::
	msgbox RadioTower_5F_Text_DirectorsOfficeSign, MSGBOX_SIGN
	end

@ ---- The boss executive (Crystal's RadioTower5FRocketBossScript). The player comes down the east
@ corridor to (17,7) and steps two left, beside him; Max watches from the studio desk. ----
RadioTower_5F_EventScript_Boss::
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, RadioTower_5F_EventScript_BossMovement_PlayerLeft
	waitmovement 0
	playbgm MUS_ENCOUNTER_ROCKET, 0
	applymovement LOCALID_RADIO_TOWER_5F_BOSS, Common_Movement_FaceRight
	waitmovement 0
	msgbox RadioTower_5F_Text_BossBefore
	closemessage
	trainerbattle_no_intro TRAINER_ROCKET_EXECUTIVE_TOWER_BOSS, RadioTower_5F_Text_BossWin
	msgbox RadioTower_5F_Text_BossAfter
	closemessage
	applymovement LOCALID_RADIO_TOWER_5F_MAX, RadioTower_5F_EventScript_BossMovement_MaxComes
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	call_if_set FLAG_BEAT_MAX_IN_SLOWPOKE_WELL, RadioTower_5F_EventScript_MaxRemembersTheWell
	msgbox RadioTower_5F_Text_MaxLeaves
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_RADIO_TOWER_5F_BOSS
	removeobject LOCALID_RADIO_TOWER_5F_JESSIE
	removeobject LOCALID_RADIO_TOWER_5F_MAX
	removeobject LOCALID_RADIO_TOWER_5F_JAMES
	setflag FLAG_CLEARED_RADIO_TOWER
	delay 30
	fadescreen FADE_FROM_BLACK
	fadedefaultbgm
	clearflag FLAG_TEMP_5
	addobject LOCALID_RADIO_TOWER_5F_DIRECTOR
	applymovement LOCALID_RADIO_TOWER_5F_DIRECTOR, RadioTower_5F_EventScript_BossMovement_DirectorComes
	waitmovement 0
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox RadioTower_5F_Text_DirectorThanks
	giveitem ITEM_CLEAR_BELL
	msgbox RadioTower_5F_Text_ClearBell
	msgbox RadioTower_5F_Text_SilverWing    @ Pokémon Reclamation: as in Pokemon Silver; Lugia waits for it (Whirl Islands)
	giveitem ITEM_SILVER_WING
	msgbox RadioTower_5F_Text_SilverWingAbout
	closemessage
	applymovement LOCALID_RADIO_TOWER_5F_DIRECTOR, RadioTower_5F_EventScript_BossMovement_DirectorLeaves
	waitmovement 0
	removeobject LOCALID_RADIO_TOWER_5F_DIRECTOR
	setflag FLAG_TEMP_5
	setvar VAR_MAP_SCENE_RADIO_TOWER_5F, 2
	releaseall
	end

RadioTower_5F_EventScript_BossMovement_PlayerLeft::
	walk_left
	walk_left
	step_end

RadioTower_5F_EventScript_BossMovement_MaxComes::
	walk_down
	walk_right
	walk_right
	walk_right
	walk_right
	face_up
	step_end

RadioTower_5F_EventScript_BossMovement_DirectorComes::
	walk_down
	walk_down
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_down
	walk_down
	walk_down
	walk_left
	step_end

RadioTower_5F_EventScript_BossMovement_DirectorLeaves::
	walk_right
	walk_up
	walk_up
	walk_up
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_up
	walk_up
	step_end

@ Issue 48: the player beat him in the SLOWPOKE WELL.
RadioTower_5F_EventScript_MaxRemembersTheWell::
	msgbox RadioTower_5F_Text_MaxRemembersTheWell
	return
