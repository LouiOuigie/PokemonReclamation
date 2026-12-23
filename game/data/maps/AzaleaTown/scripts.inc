AzaleaTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, AzaleaTown_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, AzaleaTown_OnFrame
	.byte 0

@ KURT is outside his house while the forest is restless.
AzaleaTown_OnTransition::
	setflag FLAG_TEMP_2
	goto_if_eq VAR_CELEBI_SCENE, 4, AzaleaTown_EventScript_PlaceKurt
	goto_if_eq VAR_CELEBI_SCENE, 5, AzaleaTown_EventScript_ShowKurt
	end

AzaleaTown_EventScript_PlaceKurt::
	setobjectxyperm LOCALID_AZALEA_TOWN_KURT, 11, 8
AzaleaTown_EventScript_ShowKurt::
	clearflag FLAG_TEMP_2
	end

AzaleaTown_OnFrame::
	map_script_2 VAR_CELEBI_SCENE, 4, AzaleaTown_EventScript_KurtReturnsGSBall
	.2byte 0

@ Crystal's scene: the player has followed KURT out and stands below the door (8,8).
AzaleaTown_EventScript_KurtReturnsGSBall::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_AZALEA_TOWN_KURT, AzaleaTown_Movement_KurtApproach
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox AzaleaTown_Text_KurtForestRestless
	giveitem ITEM_GS_BALL	@ cannot fail: KURT took it out of the BAG just before
	setvar VAR_CELEBI_SCENE, 5
	textcolor NPC_TEXT_COLOR_MALE
	msgbox AzaleaTown_Text_KurtGoSeeForest
	closemessage
	releaseall
	end

AzaleaTown_EventScript_Kurt::
	msgbox AzaleaTown_Text_KurtGoSeeForest, MSGBOX_NPC
	end

AzaleaTown_Movement_KurtApproach::
	walk_left
	walk_left
	step_end

AzaleaTown_EventScript_GymRocket::
	msgbox AzaleaTown_Text_GymRocket, MSGBOX_NPC
	end

AzaleaTown_EventScript_Gramps::
	goto_if_ge VAR_MAP_SCENE_AZALEA_TOWN, 3, AzaleaTown_EventScript_GrampsAfter
	msgbox AzaleaTown_Text_SlowpokeDisappeared, MSGBOX_NPC
	end

AzaleaTown_EventScript_GrampsAfter::
	msgbox AzaleaTown_Text_SlowpokeReturned, MSGBOX_NPC
	end

AzaleaTown_EventScript_Teacher::
	msgbox AzaleaTown_Text_KurtMakesBalls, MSGBOX_NPC
	end

AzaleaTown_EventScript_Youngster::
	msgbox AzaleaTown_Text_CutThroughAzalea, MSGBOX_NPC
	end

AzaleaTown_EventScript_TownSign::
	msgbox AzaleaTown_Text_TownSign, MSGBOX_SIGN
	end

AzaleaTown_EventScript_KurtsHouseSign::
	msgbox AzaleaTown_Text_KurtsHouseSign, MSGBOX_SIGN
	end

AzaleaTown_EventScript_CharcoalKilnSign::
	msgbox AzaleaTown_Text_CharcoalKilnSign, MSGBOX_SIGN
	end

AzaleaTown_EventScript_IlexForestSign::
	msgbox AzaleaTown_Text_IlexForestSign, MSGBOX_SIGN
	end

AzaleaTown_EventScript_SlowpokeWellSign::
	msgbox AzaleaTown_Text_SlowpokeWellSign, MSGBOX_SIGN
	end

AzaleaTown_EventScript_GymSign::
	msgbox AzaleaTown_Text_GymSign, MSGBOX_SIGN
	end

AzaleaTown_EventScript_FruitTree::
	msgbox AzaleaTown_Text_FruitTree, MSGBOX_SIGN
	end

@ ---- Story ----
@ VAR_MAP_SCENE_AZALEA_TOWN: 0 Rockets hold the well, 1 Kurt has gone to the
@ well and the guard has left, 2 Max beat the player (they wake in the Center),
@ 3 well cleared, 4 Silver fought.

AzaleaTown_EventScript_WellGuard::
	msgbox AzaleaTown_Text_WellGuard, MSGBOX_NPC
	end

@ Silver's second battle. Runs once the well is cleared, when the player steps
@ into the west exit lane toward Ilex Forest: (3, 12) or (3, 13). Every way out
@ of town to the west passes one of those two tiles. Silver walks in along row
@ 12 from (13, 12), out of view, and stops beside the player at x 4. Row 12
@ from x 4 to 13 has no NPCs (the youngster wanders on row 13 at x 11-13), and
@ Silver always leaves along row 12 so he never walks through anyone.
AzaleaTown_EventScript_SilverAtExit::
	lockall
	getplayerxy VAR_0x8004, VAR_0x8005
	setobjectxyperm LOCALID_AZALEA_TOWN_SILVER, 13, 12
	clearflag FLAG_HIDE_AZALEA_TOWN_SILVER
	addobject LOCALID_AZALEA_TOWN_SILVER
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_AZALEA_TOWN_SILVER, AzaleaTown_Movement_SilverApproach
	waitmovement 0
	call_if_eq VAR_0x8005, 13, AzaleaTown_EventScript_SilverStepsDown
	textcolor NPC_TEXT_COLOR_MALE
	msgbox AzaleaTown_Text_SilverChallenge
	call_if_eq VAR_JOHTO_STARTER, 0, AzaleaTown_EventScript_BattleSilverChikorita
	call_if_eq VAR_JOHTO_STARTER, 1, AzaleaTown_EventScript_BattleSilverCyndaquil
	call_if_eq VAR_JOHTO_STARTER, 2, AzaleaTown_EventScript_BattleSilverTotodile
	textcolor NPC_TEXT_COLOR_MALE
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	msgbox AzaleaTown_Text_SilverAfterBattle
	closemessage
	call_if_eq VAR_0x8005, 13, AzaleaTown_EventScript_SilverStepsBackUp
	applymovement LOCALID_AZALEA_TOWN_SILVER, AzaleaTown_Movement_SilverLeave
	waitmovement 0
	removeobject LOCALID_AZALEA_TOWN_SILVER
	setflag FLAG_HIDE_AZALEA_TOWN_SILVER
	setvar VAR_MAP_SCENE_AZALEA_TOWN, 4
	fadedefaultbgm
	releaseall
	end

AzaleaTown_EventScript_SilverStepsBackUp::
	applymovement LOCALID_AZALEA_TOWN_SILVER, Common_Movement_WalkUp
	waitmovement 0
	return

AzaleaTown_EventScript_SilverStepsDown::
	applymovement LOCALID_AZALEA_TOWN_SILVER, AzaleaTown_Movement_SilverStepDown
	waitmovement 0
	return

@ Silver has the starter that beats the player's. A loss whites out (the project owner, 2026-12-06).
AzaleaTown_EventScript_BattleSilverChikorita::
	trainerbattle_no_intro TRAINER_SILVER_AZALEA_CHIKORITA, AzaleaTown_Text_SilverDefeat
	return

AzaleaTown_EventScript_BattleSilverCyndaquil::
	trainerbattle_no_intro TRAINER_SILVER_AZALEA_CYNDAQUIL, AzaleaTown_Text_SilverDefeat
	return

AzaleaTown_EventScript_BattleSilverTotodile::
	trainerbattle_no_intro TRAINER_SILVER_AZALEA_TOTODILE, AzaleaTown_Text_SilverDefeat
	return

@ From (13, 12) to (4, 12)
AzaleaTown_Movement_SilverApproach::
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

AzaleaTown_Movement_SilverStepDown::
	walk_down
	walk_in_place_faster_left
	step_end

AzaleaTown_Movement_SilverLeave::
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	step_end
