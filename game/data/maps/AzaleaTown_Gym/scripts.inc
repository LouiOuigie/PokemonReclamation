AzaleaTown_Gym_MapScripts::
	.byte 0

AzaleaTown_Gym_EventScript_GymGuy::
	msgbox AzaleaTown_Gym_Text_GymGuyAdvice, MSGBOX_NPC
	end

AzaleaTown_Gym_EventScript_GymStatue::
	msgbox AzaleaTown_Gym_Text_GymStatue, MSGBOX_SIGN
	end

AzaleaTown_Gym_EventScript_Amy::
	trainerbattle_double TRAINER_TWINS_AMY_AND_MAY, AzaleaTown_Gym_Text_AmyIntro, AzaleaTown_Gym_Text_AmyDefeat, AzaleaTown_Gym_Text_AmyNotEnoughMons
	msgbox AzaleaTown_Gym_Text_AmyPostBattle, MSGBOX_AUTOCLOSE
	end

AzaleaTown_Gym_EventScript_May::
	trainerbattle_double TRAINER_TWINS_AMY_AND_MAY, AzaleaTown_Gym_Text_MayIntro, AzaleaTown_Gym_Text_MayDefeat, AzaleaTown_Gym_Text_MayNotEnoughMons
	msgbox AzaleaTown_Gym_Text_MayPostBattle, MSGBOX_AUTOCLOSE
	end

AzaleaTown_Gym_EventScript_Benny::
	trainerbattle_single TRAINER_BUG_CATCHER_BENNY, AzaleaTown_Gym_Text_BennyIntro, AzaleaTown_Gym_Text_BennyDefeat
	msgbox AzaleaTown_Gym_Text_BennyPostBattle, MSGBOX_AUTOCLOSE
	end

AzaleaTown_Gym_EventScript_Al::
	trainerbattle_single TRAINER_BUG_CATCHER_AL, AzaleaTown_Gym_Text_AlIntro, AzaleaTown_Gym_Text_AlDefeat
	msgbox AzaleaTown_Gym_Text_AlPostBattle, MSGBOX_AUTOCLOSE
	end

AzaleaTown_Gym_EventScript_Josh::
	trainerbattle_single TRAINER_BUG_CATCHER_JOSH, AzaleaTown_Gym_Text_JoshIntro, AzaleaTown_Gym_Text_JoshDefeat
	msgbox AzaleaTown_Gym_Text_JoshPostBattle, MSGBOX_AUTOCLOSE
	end

@ ---- Bugsy ----
@ Gen 3 has no Fury Cutter TM, so Bugsy gives TM47 Steel Wing instead, a move
@ his Scyther uses.
AzaleaTown_Gym_EventScript_Bugsy::
	trainerbattle_single TRAINER_LEADER_BUGSY, AzaleaTown_Gym_Text_BugsyIntro, AzaleaTown_Gym_Text_BugsyDefeat, AzaleaTown_Gym_EventScript_DefeatedBugsy, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_BUGSY, AzaleaTown_Gym_EventScript_GiveBugsysTM
	goto_if_ge VAR_MASTERS_LEAGUE, 2, AzaleaTown_Gym_EventScript_BugsyMasters
	msgbox AzaleaTown_Gym_Text_BugsyPostBattle
	release
	end

AzaleaTown_Gym_EventScript_DefeatedBugsy::
	setflag FLAG_JOHTO_BADGE02_GET
	settrainerflag TRAINER_TWINS_AMY_AND_MAY
	settrainerflag TRAINER_BUG_CATCHER_BENNY
	settrainerflag TRAINER_BUG_CATCHER_AL
	settrainerflag TRAINER_BUG_CATCHER_JOSH
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message AzaleaTown_Gym_Text_ReceivedHiveBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	textcolor NPC_TEXT_COLOR_MALE
	msgbox AzaleaTown_Gym_Text_BugsyExplainBadge
	goto AzaleaTown_Gym_EventScript_GiveBugsysTM
	end

AzaleaTown_Gym_EventScript_GiveBugsysTM::
	msgbox AzaleaTown_Gym_Text_BugsyTakeThis
	checkitemspace ITEM_TM47
	goto_if_eq VAR_RESULT, FALSE, AzaleaTown_Gym_EventScript_NoRoomForBugsysTM
	giveitem_msg AzaleaTown_Gym_Text_ReceivedTM47FromBugsy, ITEM_TM47
	setflag FLAG_GOT_TM_FROM_BUGSY
	msgbox AzaleaTown_Gym_Text_BugsyExplainTM
	release
	end

AzaleaTown_Gym_EventScript_NoRoomForBugsysTM::
	msgbox AzaleaTown_Gym_Text_BugsyNoRoom
	release
	end

@ Pokémon Reclamation, the Masters League: BUGSY's full team (the project owner's, 2026-12-24), from the summit on.
@ The player may take the battle or leave it, as often as they like.
AzaleaTown_Gym_EventScript_BugsyMasters::
	goto_if_defeated TRAINER_LEADER_BUGSY_MASTERS, AzaleaTown_Gym_EventScript_BugsyMastersAgain
	msgbox AzaleaTown_Gym_Text_BugsyMastersChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, AzaleaTown_Gym_EventScript_BugsyMastersDeclined
	goto AzaleaTown_Gym_EventScript_BugsyMastersBattle

AzaleaTown_Gym_EventScript_BugsyMastersAgain::
	msgbox AzaleaTown_Gym_Text_BugsyMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, AzaleaTown_Gym_EventScript_BugsyMastersDeclined
AzaleaTown_Gym_EventScript_BugsyMastersBattle::
	msgbox AzaleaTown_Gym_Text_BugsyMastersAccepted
	trainerbattle_no_intro TRAINER_LEADER_BUGSY_MASTERS, AzaleaTown_Gym_Text_BugsyMastersDefeat
	textcolor NPC_TEXT_COLOR_MALE
	msgbox AzaleaTown_Gym_Text_BugsyMastersAfter
	release
	end

AzaleaTown_Gym_EventScript_BugsyMastersDeclined::
	msgbox AzaleaTown_Gym_Text_BugsyMastersDeclined
	release
	end
