EcruteakCity_Gym_MapScripts::
	.byte 0

@ ---- Morty (Haunter, Misdreavus, Stantler, Gengar; Crystal's levels +4: docs/adr/0004) ----
EcruteakCity_Gym_EventScript_Morty::
	trainerbattle_single TRAINER_LEADER_MORTY, EcruteakCity_Gym_Text_MortyIntro, EcruteakCity_Gym_Text_MortyWinLoss, EcruteakCity_Gym_EventScript_DefeatedMorty, NO_MUSIC
	goto_if_unset FLAG_GOT_TM30_FROM_MORTY, EcruteakCity_Gym_EventScript_GiveShadowBall
	goto_if_ge VAR_MASTERS_LEAGUE, 2, EcruteakCity_Gym_EventScript_MortyMasters
	msgbox EcruteakCity_Gym_Text_MortyFightDone
	release
	end

EcruteakCity_Gym_EventScript_DefeatedMorty::
	setflag FLAG_JOHTO_BADGE04_GET
	settrainerflag TRAINER_SAGE_JEFFREY
	settrainerflag TRAINER_SAGE_PING
	settrainerflag TRAINER_CHANNELER_MARTHA
	settrainerflag TRAINER_CHANNELER_GRACE
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message EcruteakCity_Gym_Text_ReceivedFogBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	textcolor NPC_TEXT_COLOR_MALE
	msgbox EcruteakCity_Gym_Text_Morty_FogBadgeSpeech
EcruteakCity_Gym_EventScript_GiveShadowBall::
	checkitemspace ITEM_TM30
	goto_if_eq VAR_RESULT, FALSE, EcruteakCity_Gym_EventScript_NoRoomForShadowBall
	giveitem_msg EcruteakCity_Gym_Text_ReceivedShadowBall, ITEM_TM30
	setflag FLAG_GOT_TM30_FROM_MORTY
	msgbox EcruteakCity_Gym_Text_Morty_ShadowBallSpeech
	release
	end

EcruteakCity_Gym_EventScript_NoRoomForShadowBall::
	msgbox EcruteakCity_Gym_Text_MortyNoRoom
	release
	end

@ ---- The invisible floor: the maze (x2-7, y4-13) is dark all over. Stepping onto one of
@ Crystal's pits drops you back to the entrance, as its pit warps do. ----
EcruteakCity_Gym_EventScript_Fall::
	lockall
	playse SE_FALL
	waitse
	warp MAP_ECRUTEAK_CITY_GYM, 4, 14
	waitstate
	releaseall
	end

@ ---- Until the beasts have fled the Burned Tower, Morty is away and an old man turns the
@ player back at the door (Crystal's EcruteakGymClosed). ----
EcruteakCity_Gym_EventScript_Closed::
	goto_if_set FLAG_RELEASED_THE_BEASTS, EcruteakCity_Gym_EventScript_Open
	lockall
	msgbox EcruteakCity_Gym_Text_Closed
	closemessage
	applymovement OBJ_EVENT_ID_PLAYER, EcruteakCity_Gym_Movement_WalkDown
	waitmovement 0
	releaseall
	end

@ The door triggers (all of row 16, so the old man's warning can't be walked around) use
@ VAR_TEMP_2: the pits' triggers need VAR_TEMP_1 to stay 0.
EcruteakCity_Gym_EventScript_Open::
	setvar VAR_TEMP_2, 1
	end

EcruteakCity_Gym_EventScript_Gramps::
	msgbox EcruteakCity_Gym_Text_Closed, MSGBOX_NPC
	end

@ ---- Trainers (Crystal's teams, levels +4; Mediums are Channelers here) ----
EcruteakCity_Gym_EventScript_Jeffrey::
	trainerbattle_single TRAINER_SAGE_JEFFREY, EcruteakCity_Gym_Text_SageJeffreySeen, EcruteakCity_Gym_Text_SageJeffreyBeaten
	msgbox EcruteakCity_Gym_Text_SageJeffreyAfterBattle, MSGBOX_AUTOCLOSE
	end

EcruteakCity_Gym_EventScript_Ping::
	trainerbattle_single TRAINER_SAGE_PING, EcruteakCity_Gym_Text_SagePingSeen, EcruteakCity_Gym_Text_SagePingBeaten
	msgbox EcruteakCity_Gym_Text_SagePingAfterBattle, MSGBOX_AUTOCLOSE
	end

EcruteakCity_Gym_EventScript_Martha::
	trainerbattle_single TRAINER_CHANNELER_MARTHA, EcruteakCity_Gym_Text_MediumMarthaSeen, EcruteakCity_Gym_Text_MediumMarthaBeaten
	msgbox EcruteakCity_Gym_Text_MediumMarthaAfterBattle, MSGBOX_AUTOCLOSE
	end

EcruteakCity_Gym_EventScript_Grace::
	trainerbattle_single TRAINER_CHANNELER_GRACE, EcruteakCity_Gym_Text_MediumGraceSeen, EcruteakCity_Gym_Text_MediumGraceBeaten
	msgbox EcruteakCity_Gym_Text_MediumGraceAfterBattle, MSGBOX_AUTOCLOSE
	end

EcruteakCity_Gym_EventScript_GymGuide::
	goto_if_defeated TRAINER_LEADER_MORTY, EcruteakCity_Gym_EventScript_GymGuideWon
	msgbox EcruteakCity_Gym_Text_Guide, MSGBOX_NPC
	end

EcruteakCity_Gym_EventScript_GymGuideWon::
	msgbox EcruteakCity_Gym_Text_GuideWin, MSGBOX_NPC
	end

EcruteakCity_Gym_EventScript_Statue::
	msgbox EcruteakCity_Gym_Text_Statue, MSGBOX_SIGN
	end

EcruteakCity_Gym_Movement_WalkDown::
	walk_down
	step_end

@ Pokémon Reclamation, the Masters League: MORTY's full team (the project owner's, 2026-12-24), from the summit on.
@ The player may take the battle or leave it, as often as they like.
EcruteakCity_Gym_EventScript_MortyMasters::
	goto_if_defeated TRAINER_LEADER_MORTY_MASTERS, EcruteakCity_Gym_EventScript_MortyMastersAgain
	msgbox EcruteakCity_Gym_Text_MortyMastersChallenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, EcruteakCity_Gym_EventScript_MortyMastersDeclined
	goto EcruteakCity_Gym_EventScript_MortyMastersBattle

EcruteakCity_Gym_EventScript_MortyMastersAgain::
	msgbox EcruteakCity_Gym_Text_MortyMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, EcruteakCity_Gym_EventScript_MortyMastersDeclined
EcruteakCity_Gym_EventScript_MortyMastersBattle::
	msgbox EcruteakCity_Gym_Text_MortyMastersAccepted
	trainerbattle_no_intro TRAINER_LEADER_MORTY_MASTERS, EcruteakCity_Gym_Text_MortyMastersDefeat
	textcolor NPC_TEXT_COLOR_MALE
	msgbox EcruteakCity_Gym_Text_MortyMastersAfter
	release
	end

EcruteakCity_Gym_EventScript_MortyMastersDeclined::
	msgbox EcruteakCity_Gym_Text_MortyMastersDeclined
	release
	end
