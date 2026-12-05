OlivineCity_MapScripts::
	.byte 0

OlivineCity_EventScript_Sailor1::
	msgbox OlivineCity_Text_Sailor1, MSGBOX_NPC
	end

OlivineCity_EventScript_Youngster::
	msgbox OlivineCity_Text_Youngster, MSGBOX_NPC
	end

OlivineCity_EventScript_Sailor2::
	msgbox OlivineCity_Text_Sailor2, MSGBOX_NPC
	end

OlivineCity_EventScript_CitySign::
	msgbox OlivineCity_Text_CitySign, MSGBOX_SIGN
	end

OlivineCity_EventScript_PortSign::
	msgbox OlivineCity_Text_PortSign, MSGBOX_SIGN
	end

OlivineCity_EventScript_GymSign::
	msgbox OlivineCity_Text_GymSign, MSGBOX_SIGN
	end

OlivineCity_EventScript_LighthouseSign::
	msgbox OlivineCity_Text_LighthouseSign, MSGBOX_SIGN
	end

OlivineCity_EventScript_Route40Sign::
	msgbox OlivineCity_Text_Route40Sign, MSGBOX_SIGN
	end

@ Silver leaves the Gym (Jasmine is away at the Lighthouse) and passes the player.
OlivineCity_EventScript_Silver::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	playse SE_EXIT
	addobject LOCALID_OLIVINE_CITY_SILVER
	waitse
	applymovement LOCALID_OLIVINE_CITY_SILVER, OlivineCity_Movement_SilverApproach
	waitmovement 0
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox OlivineCity_Text_Silver
	closemessage
	applymovement LOCALID_OLIVINE_CITY_SILVER, OlivineCity_Movement_SilverLeave
	waitmovement 0
	removeobject LOCALID_OLIVINE_CITY_SILVER
	setflag FLAG_HIDE_OLIVINE_CITY_SILVER
	setvar VAR_MAP_SCENE_OLIVINE_CITY, 1
	fadedefaultbgm
	releaseall
	end

OlivineCity_Movement_SilverApproach::
	walk_right
	walk_right
	step_end

OlivineCity_Movement_SilverLeave::
	walk_left
	walk_left
	walk_left
	walk_left
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

@ Gold's third battle, at the Lighthouse door. Losing costs nothing, as in Violet City.
OlivineCity_EventScript_Gold::
	lockall
	clearflag FLAG_HIDE_OLIVINE_CITY_GOLD
	addobject LOCALID_OLIVINE_CITY_GOLD
	textcolor NPC_TEXT_COLOR_MALE
	msgbox OlivineCity_Text_GoldWaitUp
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_OLIVINE_CITY_GOLD, OlivineCity_Movement_GoldRunIn
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox OlivineCity_Text_GoldChallenge
	call_if_eq VAR_JOHTO_STARTER, 0, OlivineCity_EventScript_GoldTotodile
	call_if_eq VAR_JOHTO_STARTER, 1, OlivineCity_EventScript_GoldChikorita
	call_if_eq VAR_JOHTO_STARTER, 2, OlivineCity_EventScript_GoldCyndaquil
	textcolor NPC_TEXT_COLOR_MALE
	msgbox OlivineCity_Text_GoldAfterBattle
	closemessage
	applymovement LOCALID_OLIVINE_CITY_GOLD, OlivineCity_Movement_GoldLeave
	waitmovement 0
	removeobject LOCALID_OLIVINE_CITY_GOLD
	setflag FLAG_HIDE_OLIVINE_CITY_GOLD
	setvar VAR_MAP_SCENE_OLIVINE_LIGHTHOUSE_GOLD, 1
	releaseall
	end

OlivineCity_Movement_GoldRunIn::
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_right
	step_end

OlivineCity_Movement_GoldLeave::
	walk_left
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

OlivineCity_EventScript_GoldTotodile::
	trainerbattle_earlyrival TRAINER_GOLD_OLIVINE_CITY_TOTODILE, RIVAL_BATTLE_HEAL_AFTER, OlivineCity_Text_GoldDefeat, OlivineCity_Text_GoldVictory
	return

OlivineCity_EventScript_GoldChikorita::
	trainerbattle_earlyrival TRAINER_GOLD_OLIVINE_CITY_CHIKORITA, RIVAL_BATTLE_HEAL_AFTER, OlivineCity_Text_GoldDefeat, OlivineCity_Text_GoldVictory
	return

OlivineCity_EventScript_GoldCyndaquil::
	trainerbattle_earlyrival TRAINER_GOLD_OLIVINE_CITY_CYNDAQUIL, RIVAL_BATTLE_HEAL_AFTER, OlivineCity_Text_GoldDefeat, OlivineCity_Text_GoldVictory
	return
