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

VioletCity_EventScript_FruitTree::
	msgbox VioletCity_Text_FruitTree, MSGBOX_SIGN
	end

@ Gold's second battle. Runs when the player steps out of the Gym, at (21, 20),
@ with the Zephyr Badge. Gold comes along the street from the east, out of view.
VioletCity_EventScript_GoldAfterGym::
	lockall
	clearflag FLAG_HIDE_VIOLET_CITY_GOLD
	addobject LOCALID_VIOLET_CITY_GOLD
	applymovement LOCALID_VIOLET_CITY_GOLD, VioletCity_Movement_GoldApproach
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_GoldChallenge
	call_if_eq VAR_JOHTO_STARTER, 0, VioletCity_EventScript_BattleGoldTotodile
	call_if_eq VAR_JOHTO_STARTER, 1, VioletCity_EventScript_BattleGoldChikorita
	call_if_eq VAR_JOHTO_STARTER, 2, VioletCity_EventScript_BattleGoldCyndaquil
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_GoldAfterBattle
	closemessage
	applymovement LOCALID_VIOLET_CITY_GOLD, VioletCity_Movement_GoldLeave
	waitmovement 0
	removeobject LOCALID_VIOLET_CITY_GOLD
	setflag FLAG_HIDE_VIOLET_CITY_GOLD
	setvar VAR_MAP_SCENE_VIOLET_CITY, 2
	releaseall
	end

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

@ From (30, 21) west along the street to (22, 21), then up beside the player
VioletCity_Movement_GoldApproach::
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_up
	walk_in_place_faster_left
	step_end

VioletCity_Movement_GoldLeave::
	walk_fast_down
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	step_end
