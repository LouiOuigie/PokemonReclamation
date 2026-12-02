VioletCity_MapScripts::
	.byte 0

VioletCity_EventScript_Earl::
	msgbox VioletCity_Text_Earl, MSGBOX_NPC
	end

VioletCity_EventScript_Lass::
	msgbox VioletCity_Text_GhostsInSproutTower, MSGBOX_NPC
	end

VioletCity_EventScript_SuperNerd::
	msgbox VioletCity_Text_ReadyForPrimeTime, MSGBOX_NPC
	end

VioletCity_EventScript_Gramps::
	msgbox VioletCity_Text_FalknerIsAFineTrainer, MSGBOX_NPC
	end

VioletCity_EventScript_Youngster::
	msgbox VioletCity_Text_WigglyTree, MSGBOX_NPC
	end

VioletCity_EventScript_CitySign::
	msgbox VioletCity_Text_CitySign, MSGBOX_SIGN
	end

VioletCity_EventScript_GymSign::
	msgbox VioletCity_Text_GymSign, MSGBOX_SIGN
	end

VioletCity_EventScript_SproutTowerSign::
	msgbox VioletCity_Text_SproutTowerSign, MSGBOX_SIGN
	end

VioletCity_EventScript_AcademySign::
	msgbox VioletCity_Text_AcademySign, MSGBOX_SIGN
	end

VioletCity_EventScript_Route32Sign::
	msgbox VioletCity_Text_Route32Sign, MSGBOX_SIGN
	end

VioletCity_EventScript_FruitTree::
	msgbox VioletCity_Text_FruitTree, MSGBOX_SIGN
	end

@ Gold's second battle. Runs when the player, holding the Zephyr Badge, steps
@ into the south exit lane at (14, 36) or (15, 36). Gold runs in along row 35
@ from the east, starting 8 tiles away and out of view, and stops just above
@ the player.
@ Afterwards he slips past the player down the other column of the lane and
@ runs south onto Route 32.
VioletCity_EventScript_GoldAtExit::
	lockall
	getplayerxy VAR_0x8004, VAR_0x8005
	addvar VAR_0x8004, 8
	setobjectxyperm LOCALID_VIOLET_CITY_GOLD, VAR_0x8004, 35
	clearflag FLAG_HIDE_VIOLET_CITY_GOLD
	addobject LOCALID_VIOLET_CITY_GOLD
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_GoldWaitUp
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_VIOLET_CITY_GOLD, VioletCity_Movement_GoldRunIn
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_GoldChallenge
	call_if_eq VAR_JOHTO_STARTER, 0, VioletCity_EventScript_BattleGoldTotodile
	call_if_eq VAR_JOHTO_STARTER, 1, VioletCity_EventScript_BattleGoldChikorita
	call_if_eq VAR_JOHTO_STARTER, 2, VioletCity_EventScript_BattleGoldCyndaquil
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_GoldAfterBattle
	closemessage
	getplayerxy VAR_0x8004, VAR_0x8005
	call_if_eq VAR_0x8004, 14, VioletCity_EventScript_GoldLeavesByEastColumn
	call_if_eq VAR_0x8004, 15, VioletCity_EventScript_GoldLeavesByWestColumn
	removeobject LOCALID_VIOLET_CITY_GOLD
	setflag FLAG_HIDE_VIOLET_CITY_GOLD
	setvar VAR_MAP_SCENE_VIOLET_CITY, 2
	releaseall
	end

VioletCity_EventScript_GoldLeavesByEastColumn::
	applymovement LOCALID_VIOLET_CITY_GOLD, VioletCity_Movement_GoldLeaveByEastColumn
	waitmovement 0
	return

VioletCity_EventScript_GoldLeavesByWestColumn::
	applymovement LOCALID_VIOLET_CITY_GOLD, VioletCity_Movement_GoldLeaveByWestColumn
	waitmovement 0
	return

@ Losing costs nothing: the party is healed and the story goes on.
VioletCity_EventScript_BattleGoldTotodile::
	trainerbattle_earlyrival TRAINER_GOLD_VIOLET_CITY_TOTODILE, RIVAL_BATTLE_HEAL_AFTER, VioletCity_Text_GoldDefeat, VioletCity_Text_GoldVictory
	return

VioletCity_EventScript_BattleGoldChikorita::
	trainerbattle_earlyrival TRAINER_GOLD_VIOLET_CITY_CHIKORITA, RIVAL_BATTLE_HEAL_AFTER, VioletCity_Text_GoldDefeat, VioletCity_Text_GoldVictory
	return

VioletCity_EventScript_BattleGoldCyndaquil::
	trainerbattle_earlyrival TRAINER_GOLD_VIOLET_CITY_CYNDAQUIL, RIVAL_BATTLE_HEAL_AFTER, VioletCity_Text_GoldDefeat, VioletCity_Text_GoldVictory
	return

VioletCity_Movement_GoldRunIn::
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_in_place_faster_down
	step_end

VioletCity_Movement_GoldLeaveByEastColumn::
	walk_fast_right
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

VioletCity_Movement_GoldLeaveByWestColumn::
	walk_fast_left
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end
