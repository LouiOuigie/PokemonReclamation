NewBarkTown_ElmsLab_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, NewBarkTown_ElmsLab_OnFrame
	.byte 0

NewBarkTown_ElmsLab_OnFrame::
	map_script_2 VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 0, NewBarkTown_ElmsLab_EventScript_MeetElm
	map_script_2 VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 4, NewBarkTown_ElmsLab_EventScript_AfterTheBreakIn
	.2byte 0

@ The player's first visit, sent by GOLD. Runs as they come through the door at (6, 12).
NewBarkTown_ElmsLab_EventScript_MeetElm::
	lockall
	applymovement LOCALID_PLAYER, NewBarkTown_ElmsLab_Movement_PlayerToElm
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_MeetElm
	msgbox NewBarkTown_ElmsLab_Text_ElmChooseOne
	setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 1
	setrespawn HEAL_LOCATION_NEW_BARK_TOWN
	releaseall
	end

@ Scene var: 0 = not been here yet, 1 = choosing, 2 = has a starter,
@ 3 = sent to Mr. Pokemon, 4 = Silver has stolen the last starter,
@ 5 = reported to the officer and handed over the Mystery Egg
NewBarkTown_ElmsLab_EventScript_Elm::
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_MALE
	goto_if_ge VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 5, NewBarkTown_ElmsLab_EventScript_ElmGymAdvice
	goto_if_ge VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 2, NewBarkTown_ElmsLab_EventScript_ElmAfterStarter
	msgbox NewBarkTown_ElmsLab_Text_ElmChooseOne
	release
	end

@ He keeps his word: "come back here and I will see to them." (He only said it until 2026-12-23.)
NewBarkTown_ElmsLab_EventScript_ElmAfterStarter::
	msgbox NewBarkTown_ElmsLab_Text_ElmSeesToPokemon
	closemessage
	call EventScript_OutOfCenterPartyHeal
	msgbox NewBarkTown_ElmsLab_Text_ElmErrandReminder
	release
	end

@ VAR_0x8004 = starter number, VAR_0x8005 = species
NewBarkTown_ElmsLab_EventScript_CyndaquilBall::
	lock
	faceplayer
	setvar VAR_0x8004, 0
	setvar VAR_0x8005, SPECIES_CYNDAQUIL
	goto NewBarkTown_ElmsLab_EventScript_StarterBall

NewBarkTown_ElmsLab_EventScript_TotodileBall::
	lock
	faceplayer
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, SPECIES_TOTODILE
	goto NewBarkTown_ElmsLab_EventScript_StarterBall

NewBarkTown_ElmsLab_EventScript_ChikoritaBall::
	lock
	faceplayer
	setvar VAR_0x8004, 2
	setvar VAR_0x8005, SPECIES_CHIKORITA
	goto NewBarkTown_ElmsLab_EventScript_StarterBall

NewBarkTown_ElmsLab_EventScript_StarterBall::
	goto_if_ge VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 2, NewBarkTown_ElmsLab_EventScript_ElmsOtherMon
	applymovement LOCALID_ELMS_LAB_ELM, Common_Movement_FaceRight
	waitmovement 0
	showmonpic VAR_0x8005, 10, 3
	textcolor NPC_TEXT_COLOR_MALE
	call_if_eq VAR_0x8004, 0, NewBarkTown_ElmsLab_EventScript_AskCyndaquil
	call_if_eq VAR_0x8004, 1, NewBarkTown_ElmsLab_EventScript_AskTotodile
	call_if_eq VAR_0x8004, 2, NewBarkTown_ElmsLab_EventScript_AskChikorita
	goto_if_eq VAR_0x8006, NO, NewBarkTown_ElmsLab_EventScript_DeclinedStarter
	hidemonpic
	removeobject VAR_LAST_TALKED
	call_if_eq VAR_0x8004, 0, NewBarkTown_ElmsLab_EventScript_HideCyndaquilBall
	call_if_eq VAR_0x8004, 1, NewBarkTown_ElmsLab_EventScript_HideTotodileBall
	call_if_eq VAR_0x8004, 2, NewBarkTown_ElmsLab_EventScript_HideChikoritaBall
	copyvar VAR_JOHTO_STARTER, VAR_0x8004
	setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 2
	setflag FLAG_SYS_POKEMON_GET
	bufferspeciesname STR_VAR_1, VAR_0x8005
	givemon VAR_0x8005, 5
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message NewBarkTown_ElmsLab_Text_ReceivedMonFromElm
	waitmessage
	playfanfare MUS_OBTAIN_KEY_ITEM
	waitfanfare
	msgbox Text_GiveNicknameToThisMon, MSGBOX_YESNO
	call_if_eq VAR_RESULT, YES, NewBarkTown_ElmsLab_EventScript_NicknameStarter
	call NewBarkTown_ElmsLab_EventScript_ElmWalkToPlayer
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_ElmTakeThese
	giveitem ITEM_POKE_BALL, 5
	giveitem ITEM_POTION
	closemessage
	call NewBarkTown_ElmsLab_EventScript_ElmWalkBack
	goto NewBarkTown_ElmsLab_EventScript_GoldArrives

@ Gold comes in for his own first Pokemon, takes the starter that beats the
@ player's, and battles them. VAR_JOHTO_STARTER: 0 Cyndaquil, 1 Totodile, 2 Chikorita.
NewBarkTown_ElmsLab_EventScript_GoldArrives::
	playse SE_DOOR
	clearflag FLAG_HIDE_ELMS_LAB_GOLD
	addobject LOCALID_ELMS_LAB_GOLD
	applymovement LOCALID_ELMS_LAB_GOLD, NewBarkTown_ElmsLab_Movement_GoldEnter
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_GoldIntro
	closemessage
	call_if_eq VAR_JOHTO_STARTER, 0, NewBarkTown_ElmsLab_EventScript_GoldTakesTotodile
	call_if_eq VAR_JOHTO_STARTER, 1, NewBarkTown_ElmsLab_EventScript_GoldTakesChikorita
	call_if_eq VAR_JOHTO_STARTER, 2, NewBarkTown_ElmsLab_EventScript_GoldTakesCyndaquil
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message NewBarkTown_ElmsLab_Text_GoldReceivedMon
	waitmessage
	playfanfare MUS_OBTAIN_KEY_ITEM
	waitfanfare
	applymovement LOCALID_ELMS_LAB_GOLD, Common_Movement_FacePlayer
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_GoldChallenge
	call_if_eq VAR_JOHTO_STARTER, 0, NewBarkTown_ElmsLab_EventScript_BattleGoldTotodile
	call_if_eq VAR_JOHTO_STARTER, 1, NewBarkTown_ElmsLab_EventScript_BattleGoldChikorita
	call_if_eq VAR_JOHTO_STARTER, 2, NewBarkTown_ElmsLab_EventScript_BattleGoldCyndaquil
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_GoldAfterBattle
	closemessage
	call_if_eq VAR_JOHTO_STARTER, 0, NewBarkTown_ElmsLab_EventScript_GoldLeavesFromX9
	call_if_eq VAR_JOHTO_STARTER, 1, NewBarkTown_ElmsLab_EventScript_GoldLeavesFromX10
	call_if_eq VAR_JOHTO_STARTER, 2, NewBarkTown_ElmsLab_EventScript_GoldLeavesFromX8
	playse SE_EXIT
	removeobject LOCALID_ELMS_LAB_GOLD
	setflag FLAG_HIDE_ELMS_LAB_GOLD
	setflag FLAG_HIDE_GOLD_AT_HOME
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_ElmErrand
	setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 3
	release
	end

@ Gold stands at (6, 6) after entering. Each ball is taken from the tile below it.
NewBarkTown_ElmsLab_EventScript_GoldTakesTotodile::
	applymovement LOCALID_ELMS_LAB_GOLD, NewBarkTown_ElmsLab_Movement_GoldToX9
	waitmovement 0
	msgbox NewBarkTown_ElmsLab_Text_GoldIllTakeThisOne
	removeobject LOCALID_ELMS_LAB_TOTODILE_BALL
	setflag FLAG_HIDE_ELMS_LAB_TOTODILE_BALL
	bufferspeciesname STR_VAR_1, SPECIES_TOTODILE
	return

NewBarkTown_ElmsLab_EventScript_GoldTakesChikorita::
	applymovement LOCALID_ELMS_LAB_GOLD, NewBarkTown_ElmsLab_Movement_GoldToX10
	waitmovement 0
	msgbox NewBarkTown_ElmsLab_Text_GoldIllTakeThisOne
	removeobject LOCALID_ELMS_LAB_CHIKORITA_BALL
	setflag FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL
	bufferspeciesname STR_VAR_1, SPECIES_CHIKORITA
	return

NewBarkTown_ElmsLab_EventScript_GoldTakesCyndaquil::
	applymovement LOCALID_ELMS_LAB_GOLD, NewBarkTown_ElmsLab_Movement_GoldToX8
	waitmovement 0
	msgbox NewBarkTown_ElmsLab_Text_GoldIllTakeThisOne
	removeobject LOCALID_ELMS_LAB_CYNDAQUIL_BALL
	setflag FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL
	bufferspeciesname STR_VAR_1, SPECIES_CYNDAQUIL
	return

@ Losing costs nothing: the party is healed and the story goes on.
NewBarkTown_ElmsLab_EventScript_BattleGoldTotodile::
	trainerbattle_earlyrival TRAINER_GOLD_ELMS_LAB_TOTODILE, RIVAL_BATTLE_HEAL_AFTER, NewBarkTown_ElmsLab_Text_GoldDefeat, NewBarkTown_ElmsLab_Text_GoldVictory
	return

NewBarkTown_ElmsLab_EventScript_BattleGoldChikorita::
	trainerbattle_earlyrival TRAINER_GOLD_ELMS_LAB_CHIKORITA, RIVAL_BATTLE_HEAL_AFTER, NewBarkTown_ElmsLab_Text_GoldDefeat, NewBarkTown_ElmsLab_Text_GoldVictory
	return

NewBarkTown_ElmsLab_EventScript_BattleGoldCyndaquil::
	trainerbattle_earlyrival TRAINER_GOLD_ELMS_LAB_CYNDAQUIL, RIVAL_BATTLE_HEAL_AFTER, NewBarkTown_ElmsLab_Text_GoldDefeat, NewBarkTown_ElmsLab_Text_GoldVictory
	return

NewBarkTown_ElmsLab_EventScript_GoldLeavesFromX8::
	applymovement LOCALID_ELMS_LAB_GOLD, NewBarkTown_ElmsLab_Movement_GoldExitFromX8
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_GoldLeavesFromX9::
	applymovement LOCALID_ELMS_LAB_GOLD, NewBarkTown_ElmsLab_Movement_GoldExitFromX9
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_GoldLeavesFromX10::
	applymovement LOCALID_ELMS_LAB_GOLD, NewBarkTown_ElmsLab_Movement_GoldExitFromX10
	waitmovement 0
	return

NewBarkTown_ElmsLab_Movement_GoldEnter::
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_in_place_faster_right
	step_end

NewBarkTown_ElmsLab_Movement_GoldToX8::
	walk_right
	walk_right
	walk_up
	step_end

NewBarkTown_ElmsLab_Movement_GoldToX9::
	walk_right
	walk_right
	walk_right
	walk_up
	step_end

NewBarkTown_ElmsLab_Movement_GoldToX10::
	walk_right
	walk_right
	walk_right
	walk_right
	walk_up
	step_end

NewBarkTown_ElmsLab_Movement_GoldExitFromX8::
	walk_down
	walk_left
	walk_left
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

NewBarkTown_ElmsLab_Movement_GoldExitFromX9::
	walk_down
	walk_left
	walk_left
	walk_left
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

NewBarkTown_ElmsLab_Movement_GoldExitFromX10::
	walk_down
	walk_left
	walk_left
	walk_left
	walk_left
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

@ Elm leaves his spot at (6, 3) and stops beside the player, wherever they took
@ the ball from. VAR_0x8008/VAR_0x8009 = player x/y; VAR_0x800A = steps east;
@ VAR_0x800B = which approach was used, for the walk back.
NewBarkTown_ElmsLab_EventScript_ElmWalkToPlayer::
	getplayerxy VAR_0x8008, VAR_0x8009
	copyvar VAR_0x800A, VAR_0x8008
	subvar VAR_0x800A, 7
	setvar VAR_0x800B, 0
	goto_if_eq VAR_0x8009, 5, NewBarkTown_ElmsLab_EventScript_ElmApproachBelowTable
	goto_if_eq VAR_0x8009, 3, NewBarkTown_ElmsLab_EventScript_ElmApproachAboveTable
	goto_if_eq VAR_0x8008, 7, NewBarkTown_ElmsLab_EventScript_ElmApproachLeftOfTable
	goto_if_eq VAR_0x8008, 11, NewBarkTown_ElmsLab_EventScript_ElmApproachRightOfTable
	return

@ Player below the table at (8..10, 5): Elm goes to the tile on their left.
NewBarkTown_ElmsLab_EventScript_ElmApproachBelowTable::
	setvar VAR_0x800B, 1
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Down2
	waitmovement 0
	call NewBarkTown_ElmsLab_EventScript_ElmWalkEast
	goto NewBarkTown_ElmsLab_EventScript_ElmFacePlayerFromLeft

@ Player above the table at (8..10, 3)
NewBarkTown_ElmsLab_EventScript_ElmApproachAboveTable::
	setvar VAR_0x800B, 2
	call NewBarkTown_ElmsLab_EventScript_ElmWalkEast
	goto NewBarkTown_ElmsLab_EventScript_ElmFacePlayerFromLeft

@ Player at (7, 4), left of the table
NewBarkTown_ElmsLab_EventScript_ElmApproachLeftOfTable::
	setvar VAR_0x800B, 3
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Down1
	waitmovement 0
	goto NewBarkTown_ElmsLab_EventScript_ElmFacePlayerFromLeft

@ Player at (11, 4), right of the table: Elm walks along the back wall to (11, 3)
NewBarkTown_ElmsLab_EventScript_ElmApproachRightOfTable::
	setvar VAR_0x800B, 4
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Right5
	waitmovement 0
	applymovement LOCALID_ELMS_LAB_ELM, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmFacePlayerFromLeft::
	applymovement LOCALID_ELMS_LAB_ELM, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmWalkEast::
	call_if_eq VAR_0x800A, 1, NewBarkTown_ElmsLab_EventScript_ElmEast1
	call_if_eq VAR_0x800A, 2, NewBarkTown_ElmsLab_EventScript_ElmEast2
	call_if_eq VAR_0x800A, 3, NewBarkTown_ElmsLab_EventScript_ElmEast3
	return

NewBarkTown_ElmsLab_EventScript_ElmEast1::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Right1
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmEast2::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Right2
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmEast3::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Right3
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmWalkWest::
	call_if_eq VAR_0x800A, 1, NewBarkTown_ElmsLab_EventScript_ElmWest1
	call_if_eq VAR_0x800A, 2, NewBarkTown_ElmsLab_EventScript_ElmWest2
	call_if_eq VAR_0x800A, 3, NewBarkTown_ElmsLab_EventScript_ElmWest3
	return

NewBarkTown_ElmsLab_EventScript_ElmWest1::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Left1
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmWest2::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Left2
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmWest3::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Left3
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmWalkBack::
	call_if_eq VAR_0x800B, 1, NewBarkTown_ElmsLab_EventScript_ElmBackFromBelow
	call_if_eq VAR_0x800B, 2, NewBarkTown_ElmsLab_EventScript_ElmWalkWest
	call_if_eq VAR_0x800B, 3, NewBarkTown_ElmsLab_EventScript_ElmBackFromLeft
	call_if_eq VAR_0x800B, 4, NewBarkTown_ElmsLab_EventScript_ElmBackFromRight
	applymovement LOCALID_ELMS_LAB_ELM, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmBackFromBelow::
	call NewBarkTown_ElmsLab_EventScript_ElmWalkWest
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Up2
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmBackFromLeft::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Up1
	waitmovement 0
	return

NewBarkTown_ElmsLab_EventScript_ElmBackFromRight::
	applymovement LOCALID_ELMS_LAB_ELM, NewBarkTown_ElmsLab_Movement_Left5
	waitmovement 0
	return

NewBarkTown_ElmsLab_Movement_Down1::
	walk_down
	step_end

NewBarkTown_ElmsLab_Movement_Down2::
	walk_down
	walk_down
	step_end

NewBarkTown_ElmsLab_Movement_Up1::
	walk_up
	step_end

NewBarkTown_ElmsLab_Movement_Up2::
	walk_up
	walk_up
	step_end

NewBarkTown_ElmsLab_Movement_Right1::
	walk_right
	step_end

NewBarkTown_ElmsLab_Movement_Right2::
	walk_right
	walk_right
	step_end

NewBarkTown_ElmsLab_Movement_Right3::
	walk_right
	walk_right
	walk_right
	step_end

NewBarkTown_ElmsLab_Movement_Right5::
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	step_end

NewBarkTown_ElmsLab_Movement_Left1::
	walk_left
	step_end

NewBarkTown_ElmsLab_Movement_Left2::
	walk_left
	walk_left
	step_end

NewBarkTown_ElmsLab_Movement_Left3::
	walk_left
	walk_left
	walk_left
	step_end

NewBarkTown_ElmsLab_Movement_Left5::
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

NewBarkTown_ElmsLab_EventScript_AskCyndaquil::
	msgbox NewBarkTown_ElmsLab_Text_TakeCyndaquil, MSGBOX_YESNO
	copyvar VAR_0x8006, VAR_RESULT
	return

NewBarkTown_ElmsLab_EventScript_AskTotodile::
	msgbox NewBarkTown_ElmsLab_Text_TakeTotodile, MSGBOX_YESNO
	copyvar VAR_0x8006, VAR_RESULT
	return

NewBarkTown_ElmsLab_EventScript_AskChikorita::
	msgbox NewBarkTown_ElmsLab_Text_TakeChikorita, MSGBOX_YESNO
	copyvar VAR_0x8006, VAR_RESULT
	return

NewBarkTown_ElmsLab_EventScript_HideCyndaquilBall::
	setflag FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL
	return

NewBarkTown_ElmsLab_EventScript_HideTotodileBall::
	setflag FLAG_HIDE_ELMS_LAB_TOTODILE_BALL
	return

NewBarkTown_ElmsLab_EventScript_HideChikoritaBall::
	setflag FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL
	return

NewBarkTown_ElmsLab_EventScript_NicknameStarter::
	setvar VAR_0x8004, 0
	call EventScript_ChangePokemonNickname
	return

NewBarkTown_ElmsLab_EventScript_DeclinedStarter::
	hidemonpic
	release
	end

NewBarkTown_ElmsLab_EventScript_ElmsOtherMon::
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox NewBarkTown_ElmsLab_Text_ElmsOtherMon
	release
	end

@ Run by the whiteout sequence when the last heal location is New Bark Town.
EventScript_AfterWhiteOutElmHeal::
	lockall
	textcolor NPC_TEXT_COLOR_MALE
	applymovement LOCALID_ELMS_LAB_ELM, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	msgbox NewBarkTown_ElmsLab_Text_ElmYouLookExhausted
	call EventScript_OutOfCenterPartyHeal
	msgbox NewBarkTown_ElmsLab_Text_ElmAllBetter
	fadedefaultbgm
	releaseall
	end

NewBarkTown_ElmsLab_EventScript_ElmGymAdvice::
	call_if_set FLAG_JOHTO_BADGE08_GET, NewBarkTown_ElmsLab_EventScript_ElmMasterBall
	goto_if_set FLAG_BEAT_JOHTO_LEAGUE, NewBarkTown_ElmsLab_EventScript_ElmChampion
	goto_if_set FLAG_JOHTO_BADGE08_GET, NewBarkTown_ElmsLab_EventScript_ElmGoToLeague
	goto_if_set FLAG_JOHTO_BADGE01_GET, NewBarkTown_ElmsLab_EventScript_ElmKeepGoing
	msgbox NewBarkTown_ElmsLab_Text_ElmGymAdviceAgain
	release
	end

@ Crystal's MASTER BALL: there ELM phones once CLAIR's badge is won; here (no phone) he gives it the
@ next time the player speaks to him, before his usual words. With no room he offers it again.
NewBarkTown_ElmsLab_EventScript_ElmMasterBall::
	goto_if_set FLAG_GOT_MASTER_BALL_FROM_ELM, EventScript_Return
	msgbox NewBarkTown_ElmsLab_Text_ElmMasterBallThanks
	checkitemspace ITEM_MASTER_BALL
	goto_if_eq VAR_RESULT, FALSE, NewBarkTown_ElmsLab_EventScript_ElmMasterBallNoRoom
	giveitem ITEM_MASTER_BALL
	setflag FLAG_GOT_MASTER_BALL_FROM_ELM
	msgbox NewBarkTown_ElmsLab_Text_ElmMasterBallExplain
	return

NewBarkTown_ElmsLab_EventScript_ElmMasterBallNoRoom::
	msgbox NewBarkTown_ElmsLab_Text_ElmMasterBallNoRoom
	return

@ From FALKNER's badge to the seventh: no more directions to VIOLET CITY.
NewBarkTown_ElmsLab_EventScript_ElmKeepGoing::
	msgbox NewBarkTown_ElmsLab_Text_ElmKeepGoing
	release
	end

@ With all eight JOHTO badges, ELM points the way to the JOHTO LEAGUE (the project owner's notes).
NewBarkTown_ElmsLab_EventScript_ElmGoToLeague::
	msgbox NewBarkTown_ElmsLab_Text_ElmGoToLeague
	release
	end

NewBarkTown_ElmsLab_EventScript_ElmChampion::
	msgbox NewBarkTown_ElmsLab_Text_ElmChampion
	release
	end

NewBarkTown_ElmsLab_EventScript_Officer::
	msgbox NewBarkTown_ElmsLab_Text_OfficerInvestigating, MSGBOX_NPC
	end

@ The player returns from Mr. Pokemon's house to find the last starter stolen.
@ Runs as they come through the door at (6, 12).
NewBarkTown_ElmsLab_EventScript_AfterTheBreakIn::
	lockall
	applymovement LOCALID_PLAYER, NewBarkTown_ElmsLab_Movement_PlayerToElm
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_ElmItWasStolen
	closemessage
	applymovement LOCALID_ELMS_LAB_OFFICER, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox NewBarkTown_ElmsLab_Text_OfficerYouMustBeTheThief
	msgbox NewBarkTown_ElmsLab_Text_ElmThisIsMyGuest
	msgbox NewBarkTown_ElmsLab_Text_OfficerDidYouGetHisName
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox NewBarkTown_ElmsLab_Text_ToldOfficerTheName
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_OfficerThanks
	closemessage
	applymovement LOCALID_ELMS_LAB_OFFICER, NewBarkTown_ElmsLab_Movement_OfficerLeaves
	waitmovement 0
	playse SE_EXIT
	removeobject LOCALID_ELMS_LAB_OFFICER
	setflag FLAG_HIDE_ELMS_LAB_OFFICER
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox NewBarkTown_ElmsLab_Text_ElmAboutTheEgg
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message NewBarkTown_ElmsLab_Text_HandedOverMysteryEgg
	waitmessage
	playfanfare MUS_OBTAIN_KEY_ITEM
	waitfanfare
	clearflag FLAG_GOT_MYSTERY_EGG
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_ElmsLab_Text_ElmGymAdvice
	setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 5
	releaseall
	end

@ From the door at (6, 12) to (6, 4), in front of Elm
NewBarkTown_ElmsLab_Movement_PlayerToElm::
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

@ From (5, 4) down the left of the centre aisle to the door
NewBarkTown_ElmsLab_Movement_OfficerLeaves::
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end
