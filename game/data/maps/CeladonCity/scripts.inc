CeladonCity_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, CeladonCity_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, CeladonCity_OnFrame
	.byte 0

CeladonCity_OnTransition::
	setflag FLAG_TEMP_2
	call_if_eq VAR_MASTERS_RIVAL_PLACE, MASTERS_PLACE_CELADON, CeladonCity_EventScript_GoldWaits
	call_if_ge VAR_MASTERS_LEAGUE, 2, CeladonCity_EventScript_ClearWayToGym
	setworldmapflag FLAG_WORLD_MAP_CELADON_CITY
	end

@ Pokémon Reclamation, the Masters League: no tree on the way to ERIKA, so nobody needs a POKéMON with CUT in the team
@ that battles her. The one inside the GYM is gone too.
CeladonCity_EventScript_ClearWayToGym::
	setflag FLAG_TEMP_13
	return

CeladonCity_EventScript_LittleGirl::
	msgbox CeladonCity_Text_GotMyKoffingInCinnabar, MSGBOX_NPC
	end

CeladonCity_EventScript_OldMan1::
	lock
	msgbox CeladonCity_Text_GymIsGreatFullOfWomen
	release
	end

CeladonCity_EventScript_Woman::
	msgbox CeladonCity_Text_GameCornerIsBadForCitysImage, MSGBOX_NPC
	end

CeladonCity_EventScript_OldMan2::
	msgbox CeladonCity_Text_BlewItAllAtSlots, MSGBOX_NPC
	end

CeladonCity_EventScript_SoftboiledTutor::
	goto EventScript_SoftboiledTutor
	end

CeladonCity_EventScript_FatMan::
	lock
	faceplayer
	msgbox CeladonCity_Text_MyTrustedPalPoliwrath
	closemessage
	applymovement LOCALID_CELADON_FAT_MAN, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

CeladonCity_EventScript_Poliwrath::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_POLIWRATH, CRY_MODE_NORMAL
	msgbox CeladonCity_Text_Poliwrath
	closemessage
	waitmoncry
	applymovement LOCALID_CELADON_POLIWRATH, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

CeladonCity_EventScript_RocketGrunt1::
	msgbox CeladonCity_Text_KeepOutOfTeamRocketsWay, MSGBOX_NPC
	end

CeladonCity_EventScript_RocketGrunt2::
	msgbox CeladonCity_Text_GetLostOrIllPunchYou, MSGBOX_NPC
	end

CeladonCity_EventScript_Boy::
	msgbox CeladonCity_Text_ScaldedTongueOnTea, MSGBOX_NPC
	end

CeladonCity_EventScript_SilphCoScientist::
	msgbox CeladonCity_Text_SomeoneStoleSilphScope, MSGBOX_NPC
	end

CeladonCity_EventScript_TrainerTips1::
	msgbox CeladonCity_Text_ExplainXAccuracyDireHit, MSGBOX_SIGN
	end

CeladonCity_EventScript_CitySign::
	msgbox CeladonCity_Text_CitySign, MSGBOX_SIGN
	end

CeladonCity_EventScript_GymSign::
	lockall
	famechecker FAMECHECKER_ERIKA, 0
	msgbox CeladonCity_Text_GymSign
	releaseall
	end

CeladonCity_EventScript_MansionSign::
	msgbox CeladonCity_Text_MansionSign, MSGBOX_SIGN
	end

CeladonCity_EventScript_DeptStoreSign::
	msgbox CeladonCity_Text_DeptStoreSign, MSGBOX_SIGN
	end

CeladonCity_EventScript_TrainerTips2::
	msgbox CeladonCity_Text_GuardSpecProtectsFromStatus, MSGBOX_SIGN
	end

CeladonCity_EventScript_PrizeExchangeSign::
	msgbox CeladonCity_Text_PrizeExchangeSign, MSGBOX_SIGN
	end

CeladonCity_EventScript_GameCornerSign::
	msgbox CeladonCity_Text_GameCornerSign, MSGBOX_SIGN
	end

CeladonCity_OnFrame::
	map_script_2 VAR_TEMP_2, 1, CeladonCity_EventScript_GoldMeetsPlayer
	.2byte 0

@ Pokémon Reclamation: GOLD waits by the GYM (data/scripts/masters_league.inc); coming out of its door starts his scene.
CeladonCity_EventScript_GoldWaits::
	clearflag FLAG_TEMP_2
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_ne VAR_0x8004, 11, EventScript_Return
	goto_if_ne VAR_0x8005, 30, EventScript_Return
	setvar VAR_TEMP_2, 1
	return

CeladonCity_EventScript_GoldMeetsPlayer::
	setvar VAR_TEMP_3, LOCALID_CELADON_GOLD
	goto MastersLeague_EventScript_GoldMeetsPlayer
