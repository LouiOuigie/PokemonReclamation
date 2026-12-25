MahoganyGym_MapScripts::
	.byte 0

MahoganyGym_EventScript_Statue::
	goto_if_set FLAG_JOHTO_BADGE07_GET, MahoganyGym_EventScript_StatueWon
	msgbox MahoganyGym_Text_Statue, MSGBOX_SIGN
	end

MahoganyGym_EventScript_StatueWon::
	msgbox MahoganyGym_Text_StatueWon, MSGBOX_SIGN
	end

MahoganyGym_EventScript_Roxanne::
	trainerbattle_single TRAINER_SKIER_ROXANNE, MahoganyGym_Text_RoxanneSeen, MahoganyGym_Text_RoxanneBeaten
	msgbox MahoganyGym_Text_RoxanneAfter, MSGBOX_AUTOCLOSE
	end

MahoganyGym_EventScript_Ronald::
	trainerbattle_single TRAINER_BOARDER_RONALD, MahoganyGym_Text_RonaldSeen, MahoganyGym_Text_RonaldBeaten
	msgbox MahoganyGym_Text_RonaldAfter, MSGBOX_AUTOCLOSE
	end

MahoganyGym_EventScript_Clarissa::
	trainerbattle_single TRAINER_SKIER_CLARISSA, MahoganyGym_Text_ClarissaSeen, MahoganyGym_Text_ClarissaBeaten
	msgbox MahoganyGym_Text_ClarissaAfter, MSGBOX_AUTOCLOSE
	end

MahoganyGym_EventScript_Brad::
	trainerbattle_single TRAINER_BOARDER_BRAD, MahoganyGym_Text_BradSeen, MahoganyGym_Text_BradBeaten
	msgbox MahoganyGym_Text_BradAfter, MSGBOX_AUTOCLOSE
	end

MahoganyGym_EventScript_Douglas::
	trainerbattle_single TRAINER_BOARDER_DOUGLAS, MahoganyGym_Text_DouglasSeen, MahoganyGym_Text_DouglasBeaten
	msgbox MahoganyGym_Text_DouglasAfter, MSGBOX_AUTOCLOSE
	end

MahoganyGym_EventScript_GymGuide::
	lock
	faceplayer
	goto_if_set FLAG_JOHTO_BADGE07_GET, MahoganyGym_EventScript_GymGuideWon
	msgbox MahoganyGym_Text_GymGuide
	release
	end

MahoganyGym_EventScript_GymGuideWon::
	msgbox MahoganyGym_Text_GymGuideWin
	release
	end

MahoganyGym_EventScript_Pryce::
	trainerbattle_single TRAINER_LEADER_PRYCE, MahoganyGym_Text_Intro, MahoganyGym_Text_Defeat, MahoganyGym_EventScript_PryceDefeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM13_FROM_PRYCE, MahoganyGym_EventScript_PryceGiveTM
	goto_if_ge VAR_MASTERS_LEAGUE, 2, MahoganyGym_EventScript_PryceMasters
	msgbox MahoganyGym_Text_After
	release
	end

MahoganyGym_EventScript_PryceDefeated::
	setflag FLAG_JOHTO_BADGE07_GET
	setvar VAR_MAP_SCENE_MAHOGANY_TOWN, 1  @ the Rockets' broadcast, outside
	settrainerflag TRAINER_SKIER_ROXANNE
	settrainerflag TRAINER_BOARDER_RONALD
	settrainerflag TRAINER_SKIER_CLARISSA
	settrainerflag TRAINER_BOARDER_BRAD
	settrainerflag TRAINER_BOARDER_DOUGLAS
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message MahoganyGym_Text_GetBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	textcolor NPC_TEXT_COLOR_MALE
	msgbox MahoganyGym_Text_BadgeSpeech
MahoganyGym_EventScript_PryceGiveTM::
	checkitemspace ITEM_TM13
	goto_if_eq VAR_RESULT, FALSE, MahoganyGym_EventScript_PryceNoRoom
	giveitem_msg MahoganyGym_Text_ReceivedTM, ITEM_TM13
	setflag FLAG_GOT_TM13_FROM_PRYCE
	msgbox MahoganyGym_Text_IceBeamSpeech
	release
	end

MahoganyGym_EventScript_PryceNoRoom::
	msgbox MahoganyGym_Text_NoRoom
	release
	end

@ Pokémon Reclamation, the Masters League: PRYCE's full team (the project owner's, 2026-12-24), from the summit on.
@ The player may take the battle or leave it, as often as they like.
MahoganyGym_EventScript_PryceMasters::
	goto_if_defeated TRAINER_LEADER_PRYCE_MASTERS, MahoganyGym_EventScript_PryceMastersAgain
	msgbox MahoganyGym_Text_PryceMastersChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MahoganyGym_EventScript_PryceMastersDeclined
	goto MahoganyGym_EventScript_PryceMastersBattle

MahoganyGym_EventScript_PryceMastersAgain::
	msgbox MahoganyGym_Text_PryceMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MahoganyGym_EventScript_PryceMastersDeclined
MahoganyGym_EventScript_PryceMastersBattle::
	msgbox MahoganyGym_Text_PryceMastersAccepted
	trainerbattle_no_intro TRAINER_LEADER_PRYCE_MASTERS, MahoganyGym_Text_PryceMastersDefeat
	textcolor NPC_TEXT_COLOR_MALE
	msgbox MahoganyGym_Text_PryceMastersAfter
	release
	end

MahoganyGym_EventScript_PryceMastersDeclined::
	msgbox MahoganyGym_Text_PryceMastersDeclined
	release
	end
