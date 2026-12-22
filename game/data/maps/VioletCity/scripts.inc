VioletCity_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, VioletCity_OnFrame
	.byte 0

VioletCity_OnFrame::
	map_script_2 VAR_MAP_SCENE_VIOLET_CITY, 1, VioletCity_EventScript_ElmsAide
	.2byte 0

@ The player comes out of the Gym with the ZEPHYRBADGE (the only way here with the scene at 1), so
@ stands at (21, 20). PROF. ELM's aide hurries in from out of view in the east along row 21, gives
@ the EGG ELM sent (Crystal's TOGEPI; the project owner, 2026-12-22: the EXP. SHARE he used to bring
@ is now given in AZALEA) and goes back the same way. With a full party he waits where he stands,
@ and after the map is loaded again where he came from, until he is spoken to with room for it.
VioletCity_EventScript_ElmsAide::
	lockall
	addobject LOCALID_VIOLET_CITY_ELMS_AIDE
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_ElmsAideThereYouAre
	closemessage
	applymovement LOCALID_VIOLET_CITY_ELMS_AIDE, VioletCity_Movement_ElmsAideArrive
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_ElmsAideGive
	setvar VAR_MAP_SCENE_VIOLET_CITY, 2
	getpartysize
	goto_if_eq VAR_RESULT, PARTY_SIZE, VioletCity_EventScript_ElmsAideNoRoom
	call VioletCity_EventScript_ElmsAideGiveEgg
	closemessage
	applymovement LOCALID_VIOLET_CITY_ELMS_AIDE, VioletCity_Movement_ElmsAideLeave
	waitmovement 0
	removeobject LOCALID_VIOLET_CITY_ELMS_AIDE
	releaseall
	end

VioletCity_EventScript_ElmsAideNoRoom::
	msgbox VioletCity_Text_ElmsAideNoRoom
	clearflag FLAG_HIDE_VIOLET_CITY_ELMS_AIDE
	releaseall
	end

VioletCity_EventScript_ElmsAideGiveEgg::
	setflag FLAG_GOT_TOGEPI_EGG_FROM_ELM
	giveegg SPECIES_TOGEPI
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message VioletCity_Text_ReceivedEgg
	waitfanfare
	waitmessage
	textcolor NPC_TEXT_COLOR_MALE
	msgbox VioletCity_Text_ElmsAideExplain
	return

@ The aide waiting with the EGG
VioletCity_EventScript_ElmsAideWaiting::
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_MALE
	getpartysize
	goto_if_eq VAR_RESULT, PARTY_SIZE, VioletCity_EventScript_ElmsAideStillNoRoom
	call VioletCity_EventScript_ElmsAideGiveEgg
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_VIOLET_CITY_ELMS_AIDE
	fadescreen FADE_FROM_BLACK
	release
	end

VioletCity_EventScript_ElmsAideStillNoRoom::
	msgbox VioletCity_Text_ElmsAideNoRoom
	release
	end

VioletCity_Movement_ElmsAideArrive::
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_in_place_faster_up
	step_end

VioletCity_Movement_ElmsAideLeave::
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	step_end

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
	setvar VAR_MAP_SCENE_VIOLET_CITY, 3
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

@ A loss whites out, as any trainer battle (the project owner, 2026-12-06); the scene plays again.
VioletCity_EventScript_BattleGoldTotodile::
	trainerbattle_no_intro TRAINER_GOLD_VIOLET_CITY_TOTODILE, VioletCity_Text_GoldDefeat
	return

VioletCity_EventScript_BattleGoldChikorita::
	trainerbattle_no_intro TRAINER_GOLD_VIOLET_CITY_CHIKORITA, VioletCity_Text_GoldDefeat
	return

VioletCity_EventScript_BattleGoldCyndaquil::
	trainerbattle_no_intro TRAINER_GOLD_VIOLET_CITY_CYNDAQUIL, VioletCity_Text_GoldDefeat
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
