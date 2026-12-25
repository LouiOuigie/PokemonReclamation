IndigoPlateau_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IndigoPlateau_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	map_script MAP_SCRIPT_ON_FRAME_TABLE, IndigoPlateau_PokemonCenter_1F_OnFrame
	.byte 0

IndigoPlateau_PokemonCenter_1F_OnTransition::
	setrespawn HEAL_LOCATION_INDIGO_PLATEAU
	@ Pokémon Reclamation: the League door (this map's warp 1) is a dynamic warp: Kanto's League, or
	@ during the Lockout the Johto League (ADR 0009), where GOLD waits beside the door once he
	@ has battled in Victory Road
	setdynamicwarp MAP_POKEMON_LEAGUE_LORELEIS_ROOM, 255, 6, 12
	setflag FLAG_HIDE_INDIGO_PLATEAU_GOLD
	setflag FLAG_HIDE_INDIGO_PLATEAU_LANCE
	goto_if_set FLAG_LOCKOUT_ACTIVE, IndigoPlateau_PokemonCenter_1F_EventScript_JohtoTransition
	goto_if_ge VAR_MASTERS_LEAGUE, 2, IndigoPlateau_PokemonCenter_1F_EventScript_MastersTransition
	specialvar VAR_RESULT, IsNationalPokedexEnabled
	call_if_eq VAR_RESULT, TRUE, IndigoPlateau_PokemonCenter_1F_EventScript_CheckBlockDoor
	end

@ The Masters League: until all eight Leaders are beaten the door leads only to the Johto League.
@ LANCE is here to say how the player stands; then he leaves for his own room.
IndigoPlateau_PokemonCenter_1F_EventScript_MastersTransition::
	specialvar VAR_RESULT, CountBeatenMastersLeaders
	goto_if_ge VAR_RESULT, 8, IndigoPlateau_PokemonCenter_1F_EventScript_MtSilverTransition
	setdynamicwarp MAP_JOHTO_LEAGUE_WILLS_ROOM, 255, 6, 15
	clearflag FLAG_HIDE_INDIGO_PLATEAU_LANCE
	end

@ GOLD beaten as CHAMPION: LANCE has found out where BLUE is. He walks up to the player who comes out
@ of the HALL OF FAME at (4,4) (VAR_TEMP_2 1), and waits for one who comes later.
IndigoPlateau_PokemonCenter_1F_EventScript_MtSilverTransition::
	goto_if_lt VAR_MASTERS_LEAGUE, 4, IndigoPlateau_PokemonCenter_1F_EventScript_End
	goto_if_set FLAG_LANCE_TOLD_OF_MT_SILVER, IndigoPlateau_PokemonCenter_1F_EventScript_HoennTransition
	clearflag FLAG_HIDE_INDIGO_PLATEAU_LANCE
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_ne VAR_0x8004, 4, IndigoPlateau_PokemonCenter_1F_EventScript_End
	goto_if_ne VAR_0x8005, 4, IndigoPlateau_PokemonCenter_1F_EventScript_End
	setvar VAR_TEMP_2, 1
IndigoPlateau_PokemonCenter_1F_EventScript_End::
	end

@ He has told it: he stays while any of HOENN's ELITE FOUR is still to beat, to say where they are.
IndigoPlateau_PokemonCenter_1F_EventScript_HoennTransition::
	call IndigoPlateau_PokemonCenter_1F_EventScript_CountHoennLeft
	goto_if_eq VAR_0x8004, 0, IndigoPlateau_PokemonCenter_1F_EventScript_End
	clearflag FLAG_HIDE_INDIGO_PLATEAU_LANCE
	end

IndigoPlateau_PokemonCenter_1F_EventScript_CheckBlockDoor::
	goto_if_set FLAG_SYS_CAN_LINK_WITH_RS, EventScript_Return
	setobjectxyperm LOCALID_LEAGUE_DOOR_GUARD, 4, 2
	return

IndigoPlateau_PokemonCenter_1F_EventScript_JohtoTransition::
	setdynamicwarp MAP_JOHTO_LEAGUE_WILLS_ROOM, 255, 6, 15
	call_if_eq VAR_RECLAMATION_SCENE, 1, IndigoPlateau_PokemonCenter_1F_EventScript_ShowLance
	call_if_eq VAR_RECLAMATION_SCENE, 2, IndigoPlateau_PokemonCenter_1F_EventScript_ShowLance
	goto_if_ne VAR_MAP_SCENE_VICTORY_ROAD_JOHTO, 1, EventScript_Return
	clearflag FLAG_HIDE_INDIGO_PLATEAU_GOLD
	end

IndigoPlateau_PokemonCenter_1F_EventScript_ShowLance::
	clearflag FLAG_HIDE_INDIGO_PLATEAU_LANCE
	return

@ Pokémon Reclamation, the lead to the Reclamation: the player comes out of the Hall of Fame at (4,4)
@ (VAR_RECLAMATION_SCENE 1) and LANCE, who missed the League hunting MAX, walks up and says where
@ he is; his DRAGONITE carries the player to MAHOGANY TOWN if they like. He waits here, offering
@ the flight, until the Reclamation is won.
IndigoPlateau_PokemonCenter_1F_OnFrame::
	map_script_2 VAR_RECLAMATION_SCENE, 1, IndigoPlateau_PokemonCenter_1F_EventScript_LanceScene
	map_script_2 VAR_TEMP_2, 1, IndigoPlateau_PokemonCenter_1F_EventScript_LanceFoundRival
	.2byte 0

IndigoPlateau_PokemonCenter_1F_EventScript_LanceScene::
	lockall
	textcolor NPC_TEXT_COLOR_MALE
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	playse SE_PIN
	applymovement LOCALID_INDIGO_PLATEAU_LANCE, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_INDIGO_PLATEAU_LANCE, IndigoPlateau_PokemonCenter_1F_Movement_LanceToPlayer
	waitmovement 0
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceFoundMax
	setvar VAR_RECLAMATION_SCENE, 2
	goto IndigoPlateau_PokemonCenter_1F_EventScript_LanceOffer

IndigoPlateau_PokemonCenter_1F_EventScript_LanceFoundRival::
	lockall
	textcolor NPC_TEXT_COLOR_MALE
	setvar VAR_TEMP_2, 2
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	playse SE_PIN
	applymovement LOCALID_INDIGO_PLATEAU_LANCE, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_INDIGO_PLATEAU_LANCE, IndigoPlateau_PokemonCenter_1F_Movement_LanceToPlayer
	waitmovement 0
	setflag FLAG_LANCE_TOLD_OF_MT_SILVER
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceFoundRival
	releaseall
	end

IndigoPlateau_PokemonCenter_1F_Movement_LanceToPlayer::
	walk_up
	walk_up
	step_end

IndigoPlateau_PokemonCenter_1F_EventScript_Lance::
	lock
	faceplayer
	goto_if_ge VAR_MASTERS_LEAGUE, 2, IndigoPlateau_PokemonCenter_1F_EventScript_LanceMasters
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceWhereMaxIs
IndigoPlateau_PokemonCenter_1F_EventScript_LanceOffer::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceOffer, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IndigoPlateau_PokemonCenter_1F_EventScript_LanceWaits
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceHoldOn
	closemessage
	playmoncry SPECIES_DRAGONITE, CRY_MODE_NORMAL
	waitmoncry
	warp MAP_MAHOGANY_TOWN, 11, 8
	waitstate
	releaseall
	end

@ He says which Leaders are still to beat.
IndigoPlateau_PokemonCenter_1F_EventScript_LanceMasters::
	goto_if_ge VAR_MASTERS_LEAGUE, 4, IndigoPlateau_PokemonCenter_1F_EventScript_LanceHoenn
	specialvar VAR_RESULT, CountBeatenMastersLeaders
	goto_if_eq VAR_RESULT, 7, IndigoPlateau_PokemonCenter_1F_EventScript_LanceMastersGiovanni
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceMastersLeft
	specialvar VAR_RESULT, BufferMastersLeadersLeft
	msgbox gStringVar4
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceMastersGiovanniLast
@ Then he says where HOENN's ELITE FOUR are, those still to beat (#130).
IndigoPlateau_PokemonCenter_1F_EventScript_LanceHoenn::
	call_if_eq VAR_MASTERS_LEAGUE, 4, IndigoPlateau_PokemonCenter_1F_EventScript_LanceRival
	call IndigoPlateau_PokemonCenter_1F_EventScript_CountHoennLeft
	goto_if_eq VAR_0x8004, 0, IndigoPlateau_PokemonCenter_1F_EventScript_LanceDone
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceHoenn
	call_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysSidney
	call_if_not_defeated TRAINER_ELITE_FOUR_PHOEBE_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysPhoebe
	call_if_not_defeated TRAINER_ELITE_FOUR_GLACIA_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysGlacia
	call_if_not_defeated TRAINER_ELITE_FOUR_DRAKE_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysDrake
IndigoPlateau_PokemonCenter_1F_EventScript_LanceDone::
	release
	end

IndigoPlateau_PokemonCenter_1F_EventScript_LanceRival::
	setflag FLAG_LANCE_TOLD_OF_MT_SILVER
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceFoundRival
	return

IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysSidney::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceSidney
	return

IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysPhoebe::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LancePhoebe
	return

IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysGlacia::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceGlacia
	return

IndigoPlateau_PokemonCenter_1F_EventScript_LanceSaysDrake::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceDrake
	return

@ VAR_0x8004: how many of HOENN's ELITE FOUR are still to beat.
IndigoPlateau_PokemonCenter_1F_EventScript_CountHoennLeft::
	setvar VAR_0x8004, 0
	call_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_OneMoreHoenn
	call_if_not_defeated TRAINER_ELITE_FOUR_PHOEBE_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_OneMoreHoenn
	call_if_not_defeated TRAINER_ELITE_FOUR_GLACIA_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_OneMoreHoenn
	call_if_not_defeated TRAINER_ELITE_FOUR_DRAKE_MASTERS, IndigoPlateau_PokemonCenter_1F_EventScript_OneMoreHoenn
	return

IndigoPlateau_PokemonCenter_1F_EventScript_OneMoreHoenn::
	addvar VAR_0x8004, 1
	return

IndigoPlateau_PokemonCenter_1F_EventScript_LanceWaits::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceWaits
	releaseall
	end

IndigoPlateau_PokemonCenter_1F_EventScript_Gold::
	goto_if_set FLAG_BEAT_JOHTO_LEAGUE, IndigoPlateau_PokemonCenter_1F_EventScript_GoldAfterLeague
	msgbox IndigoPlateau_PokemonCenter_1F_Text_GoldGoodLuck, MSGBOX_NPC
	end

IndigoPlateau_PokemonCenter_1F_EventScript_GoldAfterLeague::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_GoldAfterLeague, MSGBOX_NPC
	end

IndigoPlateau_PokemonCenter_1F_EventScript_DoorGuard::
	lock
	faceplayer
	goto_if_set FLAG_LOCKOUT_ACTIVE, IndigoPlateau_PokemonCenter_1F_EventScript_SeviiIslandComplete
	goto_if_set FLAG_BEAT_JOHTO_LEAGUE, IndigoPlateau_PokemonCenter_1F_EventScript_WhichLeague
	specialvar VAR_RESULT, IsNationalPokedexEnabled
	goto_if_eq VAR_RESULT, TRUE, IndigoPlateau_PokemonCenter_1F_EventScript_CheckSeviiIslandComplete
	msgbox IndigoPlateau_PokemonCenter_1F_Text_FaceEliteFourGoodLuck
	release
	end

IndigoPlateau_PokemonCenter_1F_EventScript_CheckSeviiIslandComplete::
	goto_if_set FLAG_SYS_CAN_LINK_WITH_RS, IndigoPlateau_PokemonCenter_1F_EventScript_SeviiIslandComplete
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LoreleiIsAbsentClosedForTimeBeing
	release
	end

IndigoPlateau_PokemonCenter_1F_EventScript_SeviiIslandComplete::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_FaceEliteFourGoodLuck
	release
	end

IndigoPlateau_PokemonCenter_1F_EventScript_GymGuy::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_GymGuyAdvice, MSGBOX_NPC
	end

IndigoPlateau_PokemonCenter_1F_EventScript_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart IndigoPlateau_PokemonCenter_1F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
IndigoPlateau_PokemonCenter_1F_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_MAX_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_NONE
	release
	end

IndigoPlateau_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse
	release
	end

@ Pokémon Reclamation, the attendant's question (the project owner, 2026-12-09): once both Leagues are open
@ (the Lockout over, the Johto League won once) she asks which ELITE FOUR the player is here for
@ and the door (this map's dynamic warp) leads there. She asks when spoken to, and the first time
@ the player steps up to the door on each visit (4,2), so the door never leads somewhere unasked.
@ On entering the Center it leads to KANTO's, as before. The Johto League fields its rematch
@ teams from the Reclamation on (its rooms' scripts) and ends in its Hall of Fame and back here, as the first time.
IndigoPlateau_PokemonCenter_1F_EventScript_WhichLeagueTrigger::
	goto_if_set FLAG_LOCKOUT_ACTIVE, IndigoPlateau_PokemonCenter_1F_EventScript_NoQuestion
	goto_if_unset FLAG_BEAT_JOHTO_LEAGUE, IndigoPlateau_PokemonCenter_1F_EventScript_NoQuestion
	lockall
	applymovement LOCALID_LEAGUE_DOOR_GUARD, Common_Movement_FacePlayer
	waitmovement 0
IndigoPlateau_PokemonCenter_1F_EventScript_WhichLeague::
	textcolor NPC_TEXT_COLOR_FEMALE
	goto_if_ge VAR_MASTERS_LEAGUE, 2, IndigoPlateau_PokemonCenter_1F_EventScript_CheckMastersLeaders
IndigoPlateau_PokemonCenter_1F_EventScript_AskWhichLeague::
	message IndigoPlateau_PokemonCenter_1F_Text_WhichEliteFour
	waitmessage
	multichoice 18, 6, MULTICHOICE_JOHTO_KANTO, TRUE
	setvar VAR_TEMP_1, 1
	goto_if_eq VAR_RESULT, 0, IndigoPlateau_PokemonCenter_1F_EventScript_ChoseJohto
	setdynamicwarp MAP_POKEMON_LEAGUE_LORELEIS_ROOM, 255, 6, 12
	msgbox IndigoPlateau_PokemonCenter_1F_Text_KantoAwaits
	releaseall
	end

IndigoPlateau_PokemonCenter_1F_EventScript_CheckMastersLeaders::
	specialvar VAR_RESULT, CountBeatenMastersLeaders
	goto_if_lt VAR_RESULT, 8, IndigoPlateau_PokemonCenter_1F_EventScript_KantoClosed
	goto_if_ge VAR_MASTERS_LEAGUE, 5, IndigoPlateau_PokemonCenter_1F_EventScript_WelcomeMaster
	goto_if_ge VAR_MASTERS_LEAGUE, 4, IndigoPlateau_PokemonCenter_1F_EventScript_AskWhichLeague
	goto_if_set FLAG_HEARD_KANTO_LEAGUE_OPENS, IndigoPlateau_PokemonCenter_1F_EventScript_AskWhichLeague  @ news only once
	setflag FLAG_HEARD_KANTO_LEAGUE_OPENS
	msgbox IndigoPlateau_PokemonCenter_1F_Text_KantoOpens
	goto IndigoPlateau_PokemonCenter_1F_EventScript_AskWhichLeague

IndigoPlateau_PokemonCenter_1F_EventScript_KantoClosed::
	setvar VAR_TEMP_1, 1
	msgbox IndigoPlateau_PokemonCenter_1F_Text_KantoClosed
	releaseall
	end

IndigoPlateau_PokemonCenter_1F_EventScript_ChoseJohto::
	setdynamicwarp MAP_JOHTO_LEAGUE_WILLS_ROOM, 255, 6, 15
	msgbox IndigoPlateau_PokemonCenter_1F_Text_JohtoAwaits
	releaseall
	end

@ A trigger that changes nothing fires again every frame the player stands on it, and they could
@ not step off: so it is switched off for this visit (neither flag changes inside the Center).
IndigoPlateau_PokemonCenter_1F_EventScript_NoQuestion::
	setvar VAR_TEMP_1, 1
	end

IndigoPlateau_PokemonCenter_1F_EventScript_LanceMastersGiovanni::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_LanceMastersGiovanni
	goto IndigoPlateau_PokemonCenter_1F_EventScript_LanceHoenn

IndigoPlateau_PokemonCenter_1F_EventScript_WelcomeMaster::
	msgbox IndigoPlateau_PokemonCenter_1F_Text_WelcomeMaster
	goto IndigoPlateau_PokemonCenter_1F_EventScript_AskWhichLeague
