IlexForest_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IlexForest_OnTransition
	.byte 0

@ ---- Who is in the forest ----
@ Crystal: the apprentice and his lost Farfetch'd arrive once Slowpoke Well is
@ cleared (VAR_MAP_SCENE_AZALEA_TOWN >= 3). The Charcoal Master joins them when
@ the bird is herded back, and all three go home once he has given HM01.
IlexForest_OnTransition::
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	call_if_eq VAR_CELEBI_SCENE, 5, IlexForest_EventScript_Restless
	call_if_unset FLAG_MET_ERIKA_IN_ILEX_FOREST, IlexForest_EventScript_TryPlaceErika
	setflag FLAG_HIDE_ILEX_FOREST_FARFETCHD
	setflag FLAG_HIDE_ILEX_FOREST_APPRENTICE
	setflag FLAG_HIDE_ILEX_FOREST_CHARCOAL_MASTER
	goto_if_set FLAG_GOT_HM01_FROM_CHARCOAL_MASTER, IlexForest_OnTransition_End
	goto_if_lt VAR_MAP_SCENE_AZALEA_TOWN, 3, IlexForest_OnTransition_End
	clearflag FLAG_HIDE_ILEX_FOREST_FARFETCHD
	clearflag FLAG_HIDE_ILEX_FOREST_APPRENTICE
	call_if_set FLAG_HERDED_FARFETCHD, IlexForest_EventScript_ShowMaster
	call IlexForest_EventScript_PlaceFarfetchd
IlexForest_OnTransition_End:
	end

@ Crystal's trees sway; here the forest is dark until CELEBI has come. (Not fog: it is
@ drawn under the treetops.)
IlexForest_EventScript_Restless::
	clearflag FLAG_TEMP_2
	setweather WEATHER_SHADE
	return

@ Until the Reclamation's credits
IlexForest_EventScript_TryPlaceErika::
	goto_if_ge VAR_RECLAMATION_SCENE, 6, EventScript_Return
	clearflag FLAG_TEMP_4
	setvar VAR_TEMP_1, 1
	return

IlexForest_EventScript_ShowMaster::
	clearflag FLAG_HIDE_ILEX_FOREST_CHARCOAL_MASTER
	return

@ The bird waits wherever it last ran to (Crystal's ten spots).
IlexForest_EventScript_PlaceFarfetchd::
	switch VAR_ILEX_FOREST_FARFETCHD
	case 2, IlexForest_EventScript_PlaceAt2
	case 3, IlexForest_EventScript_PlaceAt3
	case 4, IlexForest_EventScript_PlaceAt4
	case 5, IlexForest_EventScript_PlaceAt5
	case 6, IlexForest_EventScript_PlaceAt6
	case 7, IlexForest_EventScript_PlaceAt7
	case 8, IlexForest_EventScript_PlaceAt8
	case 9, IlexForest_EventScript_PlaceAt9
	case 10, IlexForest_EventScript_PlaceAt10
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 16, 33
	return

IlexForest_EventScript_PlaceAt2::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 17, 27
	return
IlexForest_EventScript_PlaceAt3::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 22, 26
	return
IlexForest_EventScript_PlaceAt4::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 31, 24
	return
IlexForest_EventScript_PlaceAt5::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 30, 33
	return
IlexForest_EventScript_PlaceAt6::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 26, 37
	return
IlexForest_EventScript_PlaceAt7::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 24, 33
	return
IlexForest_EventScript_PlaceAt8::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 17, 31
	return
IlexForest_EventScript_PlaceAt9::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 12, 37
	return
IlexForest_EventScript_PlaceAt10::
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 8, 30
	return

@ ---- The apprentice ----
IlexForest_EventScript_Apprentice::
	goto_if_set FLAG_HERDED_FARFETCHD, IlexForest_EventScript_ApprenticeThanks
	msgbox IlexForest_Text_ApprenticeIntro, MSGBOX_NPC
	end

IlexForest_EventScript_ApprenticeThanks::
	msgbox IlexForest_Text_ApprenticeAfter, MSGBOX_NPC
	end

@ ---- Herding the Farfetch'd ----
@ Crystal's puzzle: each time the player talks to the bird it runs to another
@ spot, chosen by which way the player is facing (so, from which side they
@ came). It plays its run, then is put exactly on the new spot, as Crystal does
@ with moveobject. Position 0 is the start and behaves as position 1.
IlexForest_EventScript_Farfetchd::
	lock
	switch VAR_ILEX_FOREST_FARFETCHD
	case 2, IlexForest_EventScript_FarfetchdAt2
	case 3, IlexForest_EventScript_FarfetchdAt3
	case 4, IlexForest_EventScript_FarfetchdAt4
	case 5, IlexForest_EventScript_FarfetchdAt5
	case 6, IlexForest_EventScript_FarfetchdAt6
	case 7, IlexForest_EventScript_FarfetchdAt7
	case 8, IlexForest_EventScript_FarfetchdAt8
	case 9, IlexForest_EventScript_FarfetchdAt9
	case 10, IlexForest_EventScript_FarfetchdAt10
	faceplayer
	msgbox IlexForest_Text_ItsTheMissingPokemon
	call IlexForest_EventScript_Kwaa
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_1to2
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo2

IlexForest_EventScript_FarfetchdAt2::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_SOUTH, IlexForest_EventScript_Farfetchd2to8
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_2to3
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo3
IlexForest_EventScript_Farfetchd2to8::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_2to8
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo8

IlexForest_EventScript_FarfetchdAt3::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_WEST, IlexForest_EventScript_Farfetchd3to2
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_3to4
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo4
IlexForest_EventScript_Farfetchd3to2::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_3to2
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo2

IlexForest_EventScript_FarfetchdAt4::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_NORTH, IlexForest_EventScript_Farfetchd4to3
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_4to5
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo5
IlexForest_EventScript_Farfetchd4to3::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_4to3
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo3

IlexForest_EventScript_FarfetchdAt5::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_NORTH, IlexForest_EventScript_Farfetchd5to4Up
	goto_if_eq VAR_RESULT, DIR_WEST, IlexForest_EventScript_Farfetchd5to7
	goto_if_eq VAR_RESULT, DIR_EAST, IlexForest_EventScript_Farfetchd5to4Right
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_5to6
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo6
IlexForest_EventScript_Farfetchd5to7::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_5to7
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo7
IlexForest_EventScript_Farfetchd5to4Up::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_5to4Up
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo4
IlexForest_EventScript_Farfetchd5to4Right::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_5to4Right
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo4

IlexForest_EventScript_FarfetchdAt6::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_EAST, IlexForest_EventScript_Farfetchd6to5
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_6to7
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo7
IlexForest_EventScript_Farfetchd6to5::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_6to5
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo5

IlexForest_EventScript_FarfetchdAt7::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_SOUTH, IlexForest_EventScript_Farfetchd7to5
	goto_if_eq VAR_RESULT, DIR_WEST, IlexForest_EventScript_Farfetchd7to6
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_7to8
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo8
IlexForest_EventScript_Farfetchd7to6::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_7to6
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo6
IlexForest_EventScript_Farfetchd7to5::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_7to5
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo5

IlexForest_EventScript_FarfetchdAt8::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_NORTH, IlexForest_EventScript_Farfetchd8to2
	goto_if_eq VAR_RESULT, DIR_WEST, IlexForest_EventScript_Farfetchd8to2
	goto_if_eq VAR_RESULT, DIR_EAST, IlexForest_EventScript_Farfetchd8to7
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_8to9
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo9
IlexForest_EventScript_Farfetchd8to7::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_8to7
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo7
IlexForest_EventScript_Farfetchd8to2::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_8to2
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo2

IlexForest_EventScript_FarfetchdAt9::
	call IlexForest_EventScript_CryAndCheckFacing
	goto_if_eq VAR_RESULT, DIR_SOUTH, IlexForest_EventScript_Farfetchd9to8Down
	goto_if_eq VAR_RESULT, DIR_EAST, IlexForest_EventScript_Farfetchd9to8Right
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_9to10
	waitmovement 0
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 8, 30
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 8, 30
	setvar VAR_ILEX_FOREST_FARFETCHD, 10
	setflag FLAG_HERDED_FARFETCHD
	clearflag FLAG_HIDE_ILEX_FOREST_CHARCOAL_MASTER
	addobject LOCALID_ILEX_FOREST_CHARCOAL_MASTER
	release
	end
IlexForest_EventScript_Farfetchd9to8Right::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_9to8Right
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo8
IlexForest_EventScript_Farfetchd9to8Down::
	applymovement LOCALID_ILEX_FOREST_FARFETCHD, IlexForest_Movement_Farfetchd_9to8Down
	waitmovement 0
	goto IlexForest_EventScript_FarfetchdTo8

IlexForest_EventScript_FarfetchdAt10::
	faceplayer
	call IlexForest_EventScript_Kwaa
	release
	end

IlexForest_EventScript_FarfetchdTo2::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 17, 27
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 17, 27
	setvar VAR_ILEX_FOREST_FARFETCHD, 2
	release
	end
IlexForest_EventScript_FarfetchdTo3::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 22, 26
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 22, 26
	setvar VAR_ILEX_FOREST_FARFETCHD, 3
	release
	end
IlexForest_EventScript_FarfetchdTo4::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 31, 24
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 31, 24
	setvar VAR_ILEX_FOREST_FARFETCHD, 4
	release
	end
IlexForest_EventScript_FarfetchdTo5::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 30, 33
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 30, 33
	setvar VAR_ILEX_FOREST_FARFETCHD, 5
	release
	end
IlexForest_EventScript_FarfetchdTo6::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 26, 37
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 26, 37
	setvar VAR_ILEX_FOREST_FARFETCHD, 6
	release
	end
IlexForest_EventScript_FarfetchdTo7::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 24, 33
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 24, 33
	setvar VAR_ILEX_FOREST_FARFETCHD, 7
	release
	end
IlexForest_EventScript_FarfetchdTo8::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 17, 31
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 17, 31
	setvar VAR_ILEX_FOREST_FARFETCHD, 8
	release
	end
IlexForest_EventScript_FarfetchdTo9::
	setobjectxy LOCALID_ILEX_FOREST_FARFETCHD, 12, 37
	setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD, 12, 37
	setvar VAR_ILEX_FOREST_FARFETCHD, 9
	release
	end

IlexForest_EventScript_CryAndCheckFacing::
	faceplayer
	call IlexForest_EventScript_Kwaa
	specialvar VAR_RESULT, GetPlayerFacingDirection
	return

IlexForest_EventScript_Kwaa::
	playmoncry SPECIES_FARFETCHD, CRY_MODE_NORMAL
	msgbox IlexForest_Text_Kwaa
	waitmoncry
	closemessage
	return

@ ---- The Charcoal Master: HM01 Cut ----
IlexForest_EventScript_CharcoalMaster::
	lock
	faceplayer
	goto_if_set FLAG_GOT_HM01_FROM_CHARCOAL_MASTER, IlexForest_EventScript_MasterAfter
	msgbox IlexForest_Text_CharcoalMasterIntro
	checkitemspace ITEM_HM01
	goto_if_eq VAR_RESULT, FALSE, IlexForest_EventScript_MasterNoRoom
	giveitem_msg IlexForest_Text_ReceivedHM01, ITEM_HM01
	setflag FLAG_GOT_HM01_FROM_CHARCOAL_MASTER
	msgbox IlexForest_Text_CharcoalMasterOutro
	closemessage
	@ Crystal sends all three home at once, off-screen.
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_ILEX_FOREST_FARFETCHD
	removeobject LOCALID_ILEX_FOREST_APPRENTICE
	removeobject LOCALID_ILEX_FOREST_CHARCOAL_MASTER
	fadescreen FADE_FROM_BLACK
	release
	end

IlexForest_EventScript_MasterNoRoom::
	msgbox IlexForest_Text_CharcoalMasterNoRoom
	release
	end

IlexForest_EventScript_MasterAfter::
	msgbox IlexForest_Text_CharcoalMasterTalkAfter
	release
	end

@ ---- Headbutt man ----
@ FireRed has no Headbutt TM, so he teaches it once, as a move tutor
@ (TUTOR_MOVE_HEADBUTT; the Pokémon that can learn it are those that could use
@ Crystal's TM02).
IlexForest_EventScript_HeadbuttGuy::
	lock
	faceplayer
	goto_if_set FLAG_TAUGHT_HEADBUTT_IN_ILEX_FOREST, IlexForest_EventScript_HeadbuttTaught
	msgbox IlexForest_Text_HeadbuttIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IlexForest_EventScript_HeadbuttDeclined
	call EventScript_CanOnlyBeLearnedOnce
	goto_if_eq VAR_RESULT, NO, IlexForest_EventScript_HeadbuttDeclined
	msgbox IlexForest_Text_HeadbuttWhichMon
	setvar VAR_0x8005, MOVETUTOR_HEADBUTT
	call EventScript_ChooseMoveTutorMon
	goto_if_eq VAR_RESULT, FALSE, IlexForest_EventScript_HeadbuttDeclined
	setflag FLAG_TAUGHT_HEADBUTT_IN_ILEX_FOREST
	goto IlexForest_EventScript_HeadbuttTaught

IlexForest_EventScript_HeadbuttDeclined::
	msgbox IlexForest_Text_HeadbuttDeclined
	release
	end

IlexForest_EventScript_HeadbuttTaught::
	msgbox IlexForest_Text_HeadbuttOutro
	release
	end

@ ---- Bug Catcher Wayne ----
IlexForest_EventScript_Wayne::
	trainerbattle_single TRAINER_BUG_CATCHER_WAYNE, IlexForest_Text_WayneIntro, IlexForest_Text_WayneDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, IlexForest_EventScript_WayneRematch
	msgbox IlexForest_Text_WaynePostBattle, MSGBOX_AUTOCLOSE
	end

IlexForest_EventScript_WayneRematch::
	trainerbattle_rematch TRAINER_BUG_CATCHER_WAYNE, IlexForest_Text_WayneIntro, IlexForest_Text_WayneDefeat
	msgbox IlexForest_Text_WaynePostBattle, MSGBOX_AUTOCLOSE
	end

@ ---- Signs ----
IlexForest_EventScript_Sign::
	msgbox IlexForest_Text_Sign, MSGBOX_SIGN
	end

@ ---- ERIKA at the shrine (the project owner, 2026-12-16) ----
@ She foreshadows CELEBI while the player is still looking for the Stolen Party. The way through the
@ forest passes (10,26), below the shrine, from either side; she stands at (10,25).
IlexForest_EventScript_Erika::
	lockall
	setvar VAR_TEMP_1, 0
	setflag FLAG_MET_ERIKA_IN_ILEX_FOREST
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox IlexForest_Text_ErikaPraying
	closemessage
	playse SE_PIN
	applymovement LOCALID_ILEX_FOREST_ERIKA, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_ILEX_FOREST_ERIKA, Common_Movement_FacePlayer
	waitmovement 0
	msgbox IlexForest_Text_ErikaShrine
	closemessage
	applymovement LOCALID_ILEX_FOREST_ERIKA, IlexForest_Movement_ErikaFacesShrine
	waitmovement 0
	msgbox IlexForest_Text_ErikaLegend
	closemessage
	applymovement LOCALID_ILEX_FOREST_ERIKA, Common_Movement_FacePlayer
	waitmovement 0
	msgbox IlexForest_Text_ErikaGoodLuck
	closemessage
	getplayerxy VAR_0x8004, VAR_0x8005
	call_if_eq VAR_0x8004, 10, IlexForest_EventScript_ErikaLeaves
	call_if_eq VAR_0x8004, 9, IlexForest_EventScript_ErikaLeavesPastPlayer
	removeobject LOCALID_ILEX_FOREST_ERIKA
	releaseall
	end

IlexForest_EventScript_ErikaLeaves::
	applymovement LOCALID_ILEX_FOREST_ERIKA, IlexForest_Movement_ErikaLeaves
	applymovement LOCALID_PLAYER, IlexForest_Movement_PlayerWatchesErika
	waitmovement 0
	return

@ The player spoke to her from (9,25), west of her.
IlexForest_EventScript_ErikaLeavesPastPlayer::
	applymovement LOCALID_ILEX_FOREST_ERIKA, IlexForest_Movement_ErikaLeavesPastPlayer
	applymovement LOCALID_PLAYER, IlexForest_Movement_PlayerWatchesErikaBelow
	waitmovement 0
	return

@ West along row 26, the way to the Route 34 gate, until out of sight
IlexForest_Movement_ErikaLeaves::
	walk_left
	walk_down
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

IlexForest_Movement_ErikaLeavesPastPlayer::
	walk_down
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

IlexForest_Movement_PlayerWatchesErika::
	delay_16
	delay_16
	walk_in_place_faster_left
	step_end

IlexForest_Movement_PlayerWatchesErikaBelow::
	delay_16
	walk_in_place_faster_down
	delay_16
	walk_in_place_faster_left
	step_end

IlexForest_Movement_ErikaFacesShrine::
	walk_in_place_faster_up
	delay_16
	step_end

@ ---- CELEBI (the project owner, 2026-12-16) ----
@ Crystal's event. VAR_CELEBI_SCENE 5: the forest is restless and the shrine takes the GS BALL; 6: the
@ BALL is in the shrine. CELEBI, level 70: FLAG_CAUGHT_CELEBI once caught; FLAG_CELEBI_FLEW_AWAY when
@ knocked out, which a win at either LEAGUE clears (EventScript_ResetLegendaries); run from, it is
@ back on the next visit (VAR_TEMP_2).
IlexForest_EventScript_Lass::
	msgbox IlexForest_Text_Lass, MSGBOX_NPC
	end

IlexForest_EventScript_Shrine::
	lockall
	goto_if_eq VAR_CELEBI_SCENE, 5, IlexForest_EventScript_ShrineHole
	goto_if_eq VAR_CELEBI_SCENE, 6, IlexForest_EventScript_ShrineWithBall
	msgbox IlexForest_Text_Shrine
	releaseall
	end

IlexForest_EventScript_ShrineHole::
	msgbox IlexForest_Text_ShrineHole, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IlexForest_EventScript_ShrineEnd
	removeitem ITEM_GS_BALL
	setvar VAR_CELEBI_SCENE, 6
	msgbox IlexForest_Text_PutInGSBall
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_ILEX_FOREST_LASS
	setweather WEATHER_NONE	@ it is light again after the battle
	fadescreen FADE_FROM_BLACK
	goto IlexForest_EventScript_Celebi
	end

IlexForest_EventScript_ShrineWithBall::
	goto_if_set FLAG_CAUGHT_CELEBI, IlexForest_EventScript_ShrineQuiet
	goto_if_set FLAG_CELEBI_FLEW_AWAY, IlexForest_EventScript_ShrineQuiet
	goto_if_eq VAR_TEMP_2, 1, IlexForest_EventScript_ShrineQuiet
	msgbox IlexForest_Text_GSBallShaking
	closemessage
	goto IlexForest_EventScript_Celebi
	end

IlexForest_EventScript_ShrineQuiet::
	msgbox IlexForest_Text_GSBallQuiet
IlexForest_EventScript_ShrineEnd::
	releaseall
	end

IlexForest_EventScript_Celebi::
	setvar VAR_TEMP_2, 1
	delay 20
	playse SE_PIN
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	fadeoutbgm 4
	applymovement LOCALID_PLAYER, IlexForest_Movement_PlayerStepsBack
	waitmovement 0
	delay 30
	special DoCelebiFlight
	waitstate
	waitse
	playmoncry SPECIES_CELEBI, CRY_MODE_ENCOUNTER
	message IlexForest_Text_Celebi
	waitmessage
	waitmoncry
	delay 20
	closemessage
	seteventmon SPECIES_CELEBI, 70
	special SetCelebiMoves
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	special StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, IlexForest_EventScript_CaughtCelebi
	call_if_eq VAR_RESULT, B_OUTCOME_WON, IlexForest_EventScript_CelebiBeaten
	bufferspeciesname STR_VAR_1, SPECIES_CELEBI
	msgbox Text_MonFlewAway
	releaseall
	end

IlexForest_EventScript_CelebiBeaten::
	setflag FLAG_CELEBI_FLEW_AWAY
	return

@ Crystal's KURT walks up from below, where the Cut tree may stand; here he comes along row 26.
IlexForest_EventScript_CaughtCelebi::
	setflag FLAG_CAUGHT_CELEBI
	delay 20
	clearflag FLAG_TEMP_3
	addobject LOCALID_ILEX_FOREST_KURT
	applymovement LOCALID_ILEX_FOREST_KURT, IlexForest_Movement_KurtArrives
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox IlexForest_Text_KurtCaughtCelebi
	closemessage
	applymovement LOCALID_ILEX_FOREST_KURT, IlexForest_Movement_KurtLeaves
	waitmovement 0
	removeobject LOCALID_ILEX_FOREST_KURT
	releaseall
	end

IlexForest_Movement_PlayerStepsBack::
	lock_facing_direction
	walk_slow_down
	unlock_facing_direction
	step_end

IlexForest_Movement_KurtArrives::
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	step_end

IlexForest_Movement_KurtLeaves::
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

@ ---- The Farfetch'd's runs (Crystal's movement data; big_step = walk_fast,
@ jump_step = jump, turn_head = face, step_sleep = delay). As in Crystal the
@ run is only a show: the script then puts the bird exactly on its new spot.
IlexForest_Movement_Farfetchd_1to2:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_2to3:
	walk_fast_up
	walk_fast_up
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_down
	step_end

IlexForest_Movement_Farfetchd_2to8:
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

IlexForest_Movement_Farfetchd_3to4:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	step_end

IlexForest_Movement_Farfetchd_3to2:
	walk_fast_up
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

IlexForest_Movement_Farfetchd_4to5:
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

IlexForest_Movement_Farfetchd_4to3:
	walk_fast_left
	jump_left
	walk_fast_left
	walk_fast_left
	step_end

IlexForest_Movement_Farfetchd_5to6:
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

IlexForest_Movement_Farfetchd_5to7:
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

IlexForest_Movement_Farfetchd_5to4Up:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_right
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_5to4Right:
	walk_fast_right
	face_up
	delay_1
	face_down
	delay_1
	face_up
	delay_1
	walk_fast_down
	walk_fast_down
	lock_facing_direction
	jump_up
	delay_8
	delay_8
	unlock_facing_direction
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_6to7:
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_up
	walk_fast_up
	walk_fast_right
	walk_fast_up
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_6to5:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_7to8:
	walk_fast_up
	walk_fast_up
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

IlexForest_Movement_Farfetchd_7to6:
	walk_fast_down
	walk_fast_down
	walk_fast_left
	walk_fast_down
	walk_fast_down
	walk_fast_right
	walk_fast_right
	walk_fast_right
	step_end

IlexForest_Movement_Farfetchd_7to5:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	step_end

IlexForest_Movement_Farfetchd_8to9:
	walk_fast_down
	walk_fast_left
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

IlexForest_Movement_Farfetchd_8to7:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	step_end

IlexForest_Movement_Farfetchd_8to2:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_9to10:
	walk_fast_left
	walk_fast_left
	lock_facing_direction
	jump_right
	delay_8
	delay_8
	unlock_facing_direction
	walk_fast_left
	walk_fast_left
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_9to8Right:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

IlexForest_Movement_Farfetchd_9to8Down:
	walk_fast_left
	walk_fast_left
	lock_facing_direction
	jump_right
	delay_8
	delay_8
	unlock_facing_direction
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end
