AzaleaTown_MapScripts::
	.byte 0

AzaleaTown_EventScript_GymRocket::
	msgbox AzaleaTown_Text_GymRocket, MSGBOX_NPC
	end

AzaleaTown_EventScript_Gramps::
	msgbox AzaleaTown_Text_SlowpokeDisappeared, MSGBOX_NPC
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

@ Silver has the starter that beats the player's. Losing costs nothing.
AzaleaTown_EventScript_BattleSilverChikorita::
	trainerbattle_earlyrival TRAINER_SILVER_AZALEA_CHIKORITA, RIVAL_BATTLE_HEAL_AFTER, AzaleaTown_Text_SilverDefeat, AzaleaTown_Text_SilverVictory
	return

AzaleaTown_EventScript_BattleSilverCyndaquil::
	trainerbattle_earlyrival TRAINER_SILVER_AZALEA_CYNDAQUIL, RIVAL_BATTLE_HEAL_AFTER, AzaleaTown_Text_SilverDefeat, AzaleaTown_Text_SilverVictory
	return

AzaleaTown_EventScript_BattleSilverTotodile::
	trainerbattle_earlyrival TRAINER_SILVER_AZALEA_TOTODILE, RIVAL_BATTLE_HEAL_AFTER, AzaleaTown_Text_SilverDefeat, AzaleaTown_Text_SilverVictory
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
