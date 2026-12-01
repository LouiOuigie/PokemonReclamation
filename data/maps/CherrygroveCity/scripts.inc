CherrygroveCity_MapScripts::
	.byte 0

CherrygroveCity_EventScript_GuideGent::
	msgbox CherrygroveCity_Text_GuideGent, MSGBOX_NPC
	end

CherrygroveCity_EventScript_Teacher::
	msgbox CherrygroveCity_Text_Teacher, MSGBOX_NPC
	end

CherrygroveCity_EventScript_Youngster::
	msgbox CherrygroveCity_Text_Youngster, MSGBOX_NPC
	end

CherrygroveCity_EventScript_Fisher::
	msgbox CherrygroveCity_Text_Fisher, MSGBOX_NPC
	end

CherrygroveCity_EventScript_CitySign::
	msgbox CherrygroveCity_Text_CitySign, MSGBOX_SIGN
	end

CherrygroveCity_EventScript_GuideGentsHouseSign::
	msgbox CherrygroveCity_Text_GuideGentsHouseSign, MSGBOX_SIGN
	end

@ Silver's first battle. He has just stolen the last starter from Elm's lab and
@ comes west along the lane from Route 29 as the player heads home. He is
@ spawned and moved off-screen in the same frame, so he is never seen appearing.
@ VAR_0x8008 = 0 if the player is on the lane's top row (y 14), 1 if the bottom (y 15).
CherrygroveCity_EventScript_SilverAmbushTop::
	lockall
	setvar VAR_0x8008, 0
	clearflag FLAG_HIDE_CHERRYGROVE_CITY_SILVER
	addobject LOCALID_CHERRYGROVE_SILVER
	setobjectxy LOCALID_CHERRYGROVE_SILVER, 46, 14
	goto CherrygroveCity_EventScript_SilverAmbush

CherrygroveCity_EventScript_SilverAmbushBottom::
	lockall
	setvar VAR_0x8008, 1
	clearflag FLAG_HIDE_CHERRYGROVE_CITY_SILVER
	addobject LOCALID_CHERRYGROVE_SILVER
	setobjectxy LOCALID_CHERRYGROVE_SILVER, 46, 15
	goto CherrygroveCity_EventScript_SilverAmbush

CherrygroveCity_EventScript_SilverAmbush::
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_CHERRYGROVE_SILVER, CherrygroveCity_Movement_SilverApproach
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox CherrygroveCity_Text_SilverBeforeBattle
	copyvar VAR_0x8009, VAR_0x8008
	call_if_eq VAR_JOHTO_STARTER, 0, CherrygroveCity_EventScript_BattleSilverChikorita
	call_if_eq VAR_JOHTO_STARTER, 1, CherrygroveCity_EventScript_BattleSilverCyndaquil
	call_if_eq VAR_JOHTO_STARTER, 2, CherrygroveCity_EventScript_BattleSilverTotodile
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox CherrygroveCity_Text_SilverAfterBattle
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox CherrygroveCity_Text_TrainerCardFell
	textcolor NPC_TEXT_COLOR_MALE
	msgbox CherrygroveCity_Text_SilverGiveItBack
	closemessage
	call_if_eq VAR_0x8009, 0, CherrygroveCity_EventScript_SilverLeavesFromTopRow
	call_if_eq VAR_0x8009, 1, CherrygroveCity_EventScript_SilverLeavesFromBottomRow
	removeobject LOCALID_CHERRYGROVE_SILVER
	setflag FLAG_HIDE_CHERRYGROVE_CITY_SILVER
	setvar VAR_MAP_SCENE_CHERRYGROVE_CITY, 2
	fadedefaultbgm
	releaseall
	end

@ Losing costs nothing: the party is healed and the story goes on.
CherrygroveCity_EventScript_BattleSilverChikorita::
	trainerbattle_earlyrival TRAINER_SILVER_CHERRYGROVE_CHIKORITA, RIVAL_BATTLE_HEAL_AFTER, CherrygroveCity_Text_SilverDefeat, CherrygroveCity_Text_SilverVictory
	return

CherrygroveCity_EventScript_BattleSilverCyndaquil::
	trainerbattle_earlyrival TRAINER_SILVER_CHERRYGROVE_CYNDAQUIL, RIVAL_BATTLE_HEAL_AFTER, CherrygroveCity_Text_SilverDefeat, CherrygroveCity_Text_SilverVictory
	return

CherrygroveCity_EventScript_BattleSilverTotodile::
	trainerbattle_earlyrival TRAINER_SILVER_CHERRYGROVE_TOTODILE, RIVAL_BATTLE_HEAL_AFTER, CherrygroveCity_Text_SilverDefeat, CherrygroveCity_Text_SilverVictory
	return

CherrygroveCity_EventScript_SilverLeavesFromTopRow::
	applymovement LOCALID_CHERRYGROVE_SILVER, CherrygroveCity_Movement_SilverLeaveFromTopRow
	waitmovement 0
	return

CherrygroveCity_EventScript_SilverLeavesFromBottomRow::
	applymovement LOCALID_CHERRYGROVE_SILVER, CherrygroveCity_Movement_SilverLeaveFromBottomRow
	waitmovement 0
	return

@ He is placed at (46, y), on the Route 29 side of the map edge and out of the
@ player's view, and walks in to (39, y), one tile east of the player at (38, y).
CherrygroveCity_Movement_SilverApproach::
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

@ Around the player, up the open column at x 35 and west along row 9, out of sight
CherrygroveCity_Movement_SilverLeaveFromTopRow::
	walk_fast_down
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

CherrygroveCity_Movement_SilverLeaveFromBottomRow::
	walk_fast_up
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

CherrygroveCity_EventScript_GymSpeechHouseMailbox::
	msgbox CherrygroveCity_Text_GymSpeechHouseMailbox, MSGBOX_SIGN
	end

CherrygroveCity_EventScript_EvolutionSpeechHouseMailbox::
	msgbox CherrygroveCity_Text_EvolutionSpeechHouseMailbox, MSGBOX_SIGN
	end
