BlackthornGym_1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, BlackthornGym_1F_OnLoad
	.byte 0

@ Each 2F boulder pushed into a hole fills the lava below it (GYM_FILLS in tools/gen/blackthorn.py):
@ metatile 0x2FC is the boulder sunk in the lava, walkable.
BlackthornGym_1F_OnLoad::
	call_if_set FLAG_HIDE_BLACKTHORN_GYM_BOULDER_1, BlackthornGym_1F_EventScript_Fill1
	call_if_set FLAG_HIDE_BLACKTHORN_GYM_BOULDER_2, BlackthornGym_1F_EventScript_Fill2
	call_if_set FLAG_HIDE_BLACKTHORN_GYM_BOULDER_3, BlackthornGym_1F_EventScript_Fill3
	end

BlackthornGym_1F_EventScript_Fill1::
	setmetatile 8, 2, 0x2FC, FALSE
	setmetatile 8, 3, 0x2FC, FALSE
	return

BlackthornGym_1F_EventScript_Fill2::
	setmetatile 2, 4, 0x2FC, FALSE
	setmetatile 2, 5, 0x2FC, FALSE
	setmetatile 3, 5, 0x2FC, FALSE
	return

BlackthornGym_1F_EventScript_Fill3::
	setmetatile 8, 6, 0x2FC, FALSE
	setmetatile 8, 7, 0x2FC, FALSE
	return

BlackthornGym_1F_EventScript_Statue::
	goto_if_set FLAG_JOHTO_BADGE08_GET, BlackthornGym_1F_EventScript_StatueWon
	msgbox BlackthornGym_1F_Text_Statue, MSGBOX_SIGN
	end

BlackthornGym_1F_EventScript_StatueWon::
	msgbox BlackthornGym_1F_Text_StatueWon, MSGBOX_SIGN
	end

BlackthornGym_1F_EventScript_Mike::
	trainerbattle_single TRAINER_COOLTRAINER_MIKE, BlackthornGym_1F_Text_MikeSeen, BlackthornGym_1F_Text_MikeBeaten
	msgbox BlackthornGym_1F_Text_MikeAfter, MSGBOX_AUTOCLOSE
	end

BlackthornGym_1F_EventScript_Paul::
	trainerbattle_single TRAINER_COOLTRAINER_PAUL_BLACKTHORN, BlackthornGym_1F_Text_PaulSeen, BlackthornGym_1F_Text_PaulBeaten
	msgbox BlackthornGym_1F_Text_PaulAfter, MSGBOX_AUTOCLOSE
	end

BlackthornGym_1F_EventScript_Lola::
	trainerbattle_single TRAINER_COOLTRAINER_LOLA, BlackthornGym_1F_Text_LolaSeen, BlackthornGym_1F_Text_LolaBeaten
	msgbox BlackthornGym_1F_Text_LolaAfter, MSGBOX_AUTOCLOSE
	end

BlackthornGym_1F_EventScript_GymGuide::
	lock
	faceplayer
	goto_if_set FLAG_JOHTO_BADGE08_GET, BlackthornGym_1F_EventScript_GymGuideWon
	msgbox BlackthornGym_1F_Text_GymGuide
	release
	end

BlackthornGym_1F_EventScript_GymGuideWon::
	msgbox BlackthornGym_1F_Text_GymGuideWin
	release
	end

@ Clair (Crystal's story): beaten, she keeps the badge and sends the player to the elder's test at
@ the Dragon Shrine; the badge comes there (DragonShrine). Back here she gives TM02 DRAGON CLAW.
BlackthornGym_1F_EventScript_Clair::
	trainerbattle_single TRAINER_LEADER_CLAIR, BlackthornGym_1F_Text_Intro, BlackthornGym_1F_Text_Defeat, BlackthornGym_1F_EventScript_ClairDefeated, NO_MUSIC
	goto_if_unset FLAG_JOHTO_BADGE08_GET, BlackthornGym_1F_EventScript_ClairTooMuch
	goto_if_unset FLAG_GOT_TM02_FROM_CLAIR, BlackthornGym_1F_EventScript_ClairKeptWaiting
	goto_if_ge VAR_MASTERS_LEAGUE, 2, BlackthornGym_1F_EventScript_ClairMasters
	msgbox BlackthornGym_1F_Text_After
	release
	end

BlackthornGym_1F_EventScript_ClairDefeated::
	msgbox BlackthornGym_1F_Text_GoToDragonsDen
	setflag FLAG_HIDE_BLACKTHORN_CITY_GRAMPS
	settrainerflag TRAINER_COOLTRAINER_MIKE
	settrainerflag TRAINER_COOLTRAINER_PAUL_BLACKTHORN
	settrainerflag TRAINER_COOLTRAINER_LOLA
	settrainerflag TRAINER_COOLTRAINER_CODY
	settrainerflag TRAINER_COOLTRAINER_FRAN
	release
	end

BlackthornGym_1F_EventScript_ClairTooMuch::
	msgbox BlackthornGym_1F_Text_TooMuchToExpect
	release
	end

BlackthornGym_1F_EventScript_ClairKeptWaiting::
	msgbox BlackthornGym_1F_Text_KeptMeWaiting
BlackthornGym_1F_EventScript_ClairGiveTM::
	checkitemspace ITEM_TM02
	goto_if_eq VAR_RESULT, FALSE, BlackthornGym_1F_EventScript_ClairNoRoom
	giveitem_msg BlackthornGym_1F_Text_ReceivedTM, ITEM_TM02
	setflag FLAG_GOT_TM02_FROM_CLAIR
	msgbox BlackthornGym_1F_Text_DragonClawSpeech
	release
	end

BlackthornGym_1F_EventScript_ClairNoRoom::
	msgbox BlackthornGym_1F_Text_NoRoom
	release
	end

@ Pokémon Reclamation, the Masters League: CLAIR's full team (the project owner's, 2026-12-24), from the summit on.
@ The player may take the battle or leave it, as often as they like.
BlackthornGym_1F_EventScript_ClairMasters::
	goto_if_defeated TRAINER_LEADER_CLAIR_MASTERS, BlackthornGym_1F_EventScript_ClairMastersAgain
	msgbox BlackthornGym_1F_Text_ClairMastersChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackthornGym_1F_EventScript_ClairMastersDeclined
	goto BlackthornGym_1F_EventScript_ClairMastersBattle

BlackthornGym_1F_EventScript_ClairMastersAgain::
	msgbox BlackthornGym_1F_Text_ClairMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackthornGym_1F_EventScript_ClairMastersDeclined
BlackthornGym_1F_EventScript_ClairMastersBattle::
	msgbox BlackthornGym_1F_Text_ClairMastersAccepted
	trainerbattle_no_intro TRAINER_LEADER_CLAIR_MASTERS, BlackthornGym_1F_Text_ClairMastersDefeat
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox BlackthornGym_1F_Text_ClairMastersAfter
	release
	end

BlackthornGym_1F_EventScript_ClairMastersDeclined::
	msgbox BlackthornGym_1F_Text_ClairMastersDeclined
	release
	end
