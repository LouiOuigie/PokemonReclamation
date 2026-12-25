PewterCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PewterCity_Gym_OnTransition
	.byte 0

@ Pokémon Reclamation: ROXANNE is here only for the Masters League.
PewterCity_Gym_OnTransition::
	call_if_lt VAR_MASTERS_LEAGUE, 2, PewterCity_Gym_EventScript_HideRoxanne
	end

PewterCity_Gym_EventScript_HideRoxanne::
	setflag FLAG_TEMP_1
	return

PewterCity_Gym_EventScript_Brock::
	goto_if_ge VAR_MASTERS_LEAGUE, 2, PewterCity_Gym_EventScript_BrockMasters
	famechecker FAMECHECKER_BROCK, FCPICKSTATE_COLORED, UpdatePickStateFromSpecialVar8005
	trainerbattle_single TRAINER_LEADER_BROCK, PewterCity_Gym_Text_BrockIntro, PewterCity_Gym_Text_BrockDefeat, PewterCity_Gym_EventScript_DefeatedBrock, NO_MUSIC
	goto_if_unset FLAG_GOT_TM39_FROM_BROCK, PewterCity_Gym_EventScript_GiveTM39
	msgbox PewterCity_Gym_Text_BrockPostBattle
	release
	end

PewterCity_Gym_EventScript_DefeatedBrock::
	famechecker FAMECHECKER_BROCK, 1
	setflag FLAG_DEFEATED_BROCK
	setflag FLAG_BADGE01_GET
	setvar VAR_MAP_SCENE_PEWTER_CITY, 1
	setflag FLAG_HIDE_PEWTER_CITY_GYM_GUIDE
	clearflag FLAG_HIDE_PEWTER_CITY_RUNNING_SHOES_GUY
	set_gym_trainers 1
	goto PewterCity_Gym_EventScript_GiveTM39
	end

PewterCity_Gym_EventScript_GiveTM39::
	msgbox PewterCity_Gym_Text_TakeThisWithYou
	checkitemspace ITEM_TM39
	goto_if_eq VAR_RESULT, FALSE, PewterCity_Gym_EventScript_NoRoomForTM39
	giveitem_msg PewterCity_Gym_Text_ReceivedTM39FromBrock, ITEM_TM39
	setflag FLAG_GOT_TM39_FROM_BROCK
	msgbox PewterCity_Gym_Text_ExplainTM39
	release
	end

PewterCity_Gym_EventScript_NoRoomForTM39::
	msgbox PewterCity_Gym_Text_DontHaveRoomForThis
	release
	end

PewterCity_Gym_EventScript_Liam::
	trainerbattle_single TRAINER_CAMPER_LIAM, PewterCity_Gym_Text_LiamIntro, PewterCity_Gym_Text_LiamDefeat
	msgbox PewterCity_Gym_Text_LiamPostBattle, MSGBOX_AUTOCLOSE
	end

PewterCity_Gym_EventScript_GymGuy::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_BROCK, PewterCity_Gym_EventScript_GymGuyPostVictory
	msgbox PewterCity_Gym_Text_LetMeTakeYouToTheTop, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, PewterCity_Gym_EventScript_GymGuyTakeMeToTop
	goto_if_eq VAR_RESULT, NO, PewterCity_Gym_EventScript_GymGuyDontTakeMeToTop
	end

PewterCity_Gym_EventScript_GymGuyPostVictory::
	msgbox PewterCity_Gym_Text_YoureChampMaterial
	release
	end

PewterCity_Gym_EventScript_GymGuyTakeMeToTop::
	msgbox PewterCity_Gym_Text_LetsGetHappening
	goto PewterCity_Gym_EventScript_GymGuyAdvice
	end

PewterCity_Gym_EventScript_GymGuyDontTakeMeToTop::
	msgbox PewterCity_Gym_Text_ItsFreeLetsGetHappening
	goto PewterCity_Gym_EventScript_GymGuyAdvice
	end

PewterCity_Gym_EventScript_GymGuyAdvice::
	msgbox PewterCity_Gym_Text_TryDifferentPartyOrders
	release
	end

PewterCity_Gym_EventScript_GymStatue::
	lockall
	goto_if_set FLAG_BADGE01_GET, PewterCity_Gym_EventScript_GymStatuePostVictory
	msgbox PewterCity_Gym_Text_GymStatue
	releaseall
	end

PewterCity_Gym_EventScript_GymStatuePostVictory::
	msgbox PewterCity_Gym_Text_GymStatuePlayerWon
	releaseall
	end

@ Pokémon Reclamation, the Masters League: BROCK's real team, as often as the player likes. The first win gives
@ the MT. MOON fossil the player left behind (#109); the lab on CINNABAR revives it.
PewterCity_Gym_EventScript_BrockMasters::
	lock
	faceplayer
	goto_if_defeated TRAINER_LEADER_BROCK_MASTERS, PewterCity_Gym_EventScript_BrockMastersAgain
	goto_if_not_defeated TRAINER_LEADER_ROXANNE_MASTERS, PewterCity_Gym_EventScript_BrockRoxanneFirst
	msgbox PewterCity_Gym_Text_BrockMastersIntro
	trainerbattle_no_intro TRAINER_LEADER_BROCK_MASTERS, PewterCity_Gym_Text_BrockMastersDefeat
	setvar VAR_0x8004, MASTERS_PLACE_PEWTER
	call MastersLeague_EventScript_LeaderFell
	msgbox PewterCity_Gym_Text_BrockMastersAfter
	goto PewterCity_Gym_EventScript_GiveOtherFossil

PewterCity_Gym_EventScript_GiveOtherFossil::
	@ Nobody gets past MT. MOON without a fossil, so one of the two flags is always set. Neither changes here:
	@ FLAG_GOT_DOME_FOSSIL also picks which fossil POKéMON FUCHSIA's zoo shows.
	setvar VAR_TEMP_1, ITEM_HELIX_FOSSIL
	goto_if_unset FLAG_GOT_HELIX_FOSSIL, PewterCity_Gym_EventScript_GiveFossil
	setvar VAR_TEMP_1, ITEM_DOME_FOSSIL
PewterCity_Gym_EventScript_GiveFossil::
	checkitemspace VAR_TEMP_1
	goto_if_eq VAR_RESULT, FALSE, PewterCity_Gym_EventScript_NoRoomForTM39
	bufferitemname STR_VAR_1, VAR_TEMP_1
	giveitem_msg PewterCity_Gym_Text_ReceivedFossilFromBrock, VAR_TEMP_1, 1, MUS_OBTAIN_KEY_ITEM
	setflag FLAG_GOT_FOSSIL_FROM_BROCK
	msgbox PewterCity_Gym_Text_ExplainFossil
	release
	end

PewterCity_Gym_EventScript_BrockMastersAgain::
	goto_if_unset FLAG_GOT_FOSSIL_FROM_BROCK, PewterCity_Gym_EventScript_GiveOtherFossil
	msgbox PewterCity_Gym_Text_BrockMastersAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PewterCity_Gym_EventScript_BrockMastersNotNow
	msgbox PewterCity_Gym_Text_BrockMastersReady
	trainerbattle_no_intro TRAINER_LEADER_BROCK_MASTERS, PewterCity_Gym_Text_BrockMastersDefeat
	msgbox PewterCity_Gym_Text_BrockMastersAfterAgain
	release
	end

PewterCity_Gym_EventScript_BrockMastersNotNow::
	msgbox PewterCity_Gym_Text_BrockMastersNotNow
	release
	end

PewterCity_Gym_EventScript_BrockRoxanneFirst::
	msgbox PewterCity_Gym_Text_BrockRoxanneFirst
	release
	end

@ ROXANNE, the HOENN LEAGUE's Leader of RUSTBORO, stands before BROCK. Beaten, she battles again when asked.
PewterCity_Gym_EventScript_Roxanne::
	trainerbattle_single TRAINER_LEADER_ROXANNE_MASTERS, PewterCity_Gym_Text_RoxanneIntro, PewterCity_Gym_Text_RoxanneDefeat, PewterCity_Gym_EventScript_RoxannePostBattle
	msgbox PewterCity_Gym_Text_RoxanneAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PewterCity_Gym_EventScript_RoxannePostBattle
	msgbox PewterCity_Gym_Text_RoxanneReady
	trainerbattle_no_intro TRAINER_LEADER_ROXANNE_MASTERS, PewterCity_Gym_Text_RoxanneDefeat
@ She says it as soon as she is beaten too: it is how the player first hears of HOENN's ELITE FOUR (#130).
PewterCity_Gym_EventScript_RoxannePostBattle::
	msgbox PewterCity_Gym_Text_RoxannePostBattle
	call_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY_MASTERS, PewterCity_Gym_EventScript_RoxanneHoenn
	release
	end

PewterCity_Gym_EventScript_RoxanneHoenn::
	msgbox PewterCity_Gym_Text_RoxanneHoenn
	return
