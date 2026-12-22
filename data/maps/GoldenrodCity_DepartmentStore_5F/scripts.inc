GoldenrodCity_DepartmentStore_5F_MapScripts::
	.byte 0

GoldenrodCity_DepartmentStore_5F_EventScript_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart GoldenrodCity_DepartmentStore_5F_EventScript_Clerk_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
GoldenrodCity_DepartmentStore_5F_EventScript_Clerk_Items::
	.2byte ITEM_TM33
	.2byte ITEM_TM41
	.2byte ITEM_TM48
	.2byte ITEM_TM03 @ from here on: TMs found nowhere else in Johto
	.2byte ITEM_TM05
	.2byte ITEM_TM06 @ TOXIC, HAIL, BULK UP: the project owner's choice, 2026-12-15
	.2byte ITEM_TM07
	.2byte ITEM_TM08
	.2byte ITEM_TM09
	.2byte ITEM_TM16
	.2byte ITEM_TM18
	.2byte ITEM_TM31 @ BRICK BREAK, 2026-12-22
	.2byte ITEM_TM32
	.2byte ITEM_TM43
	.2byte ITEM_NONE
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_Lass::
	msgbox GoldenrodCity_DepartmentStore_5F_Text_Lass, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_5F_EventScript_PokefanM::
	msgbox GoldenrodCity_DepartmentStore_5F_Text_PokefanM, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_5F_EventScript_FloorSign::
	msgbox GoldenrodCity_DepartmentStore_5F_Text_FloorSign, MSGBOX_SIGN
	end

GoldenrodCity_DepartmentStore_5F_EventScript_TMReceptionist::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM_FROM_GOLDENROD_RECEPTIONIST, GoldenrodCity_DepartmentStore_5F_EventScript_ReceptionistDone
	specialvar VAR_RESULT, GetLeadMonFriendship
	msgbox GoldenrodCity_DepartmentStore_5F_Text_ReceptionistOhYourMon
	goto_if_ge VAR_RESULT, 4, GoldenrodCity_DepartmentStore_5F_EventScript_GiveReturn
	goto_if_le VAR_RESULT, 1, GoldenrodCity_DepartmentStore_5F_EventScript_GiveFrustration
	msgbox GoldenrodCity_DepartmentStore_5F_Text_ReceptionistItsAdorable
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_GiveReturn::
	msgbox GoldenrodCity_DepartmentStore_5F_Text_ReceptionistPerfectMove
	checkitemspace ITEM_TM27
	goto_if_eq VAR_RESULT, FALSE, GoldenrodCity_DepartmentStore_5F_EventScript_ReceptionistNoRoom
	giveitem ITEM_TM27
	setflag FLAG_GOT_TM_FROM_GOLDENROD_RECEPTIONIST
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_GiveFrustration::
	msgbox GoldenrodCity_DepartmentStore_5F_Text_ReceptionistLooksEvil
	checkitemspace ITEM_TM21
	goto_if_eq VAR_RESULT, FALSE, GoldenrodCity_DepartmentStore_5F_EventScript_ReceptionistNoRoom
	giveitem ITEM_TM21
	setflag FLAG_GOT_TM_FROM_GOLDENROD_RECEPTIONIST
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_ReceptionistNoRoom::
	msgbox GoldenrodCity_DepartmentStore_5F_Text_ReceptionistNoRoom
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_ReceptionistDone::
	msgbox GoldenrodCity_DepartmentStore_5F_Text_ReceptionistPerfectTMs
	release
	end

@ Mike trades his MAKUHITA MUSCLE for an ABRA (Crystal's Mike gives a MACHOP;
@ trades here give Gen 2 or 3 POKéMON, the project owner's rule).
GoldenrodCity_DepartmentStore_5F_EventScript_Mike::
	lock
	faceplayer
	setvar VAR_0x8008, INGAME_TRADE_MAKUHITA
	call EventScript_GetInGameTradeSpeciesInfo
	goto_if_set FLAG_DID_MUSCLE_TRADE, GoldenrodCity_DepartmentStore_5F_EventScript_MikeAlreadyTraded
	msgbox Trade_Text_LookingForMonWannaTradeForMon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, GoldenrodCity_DepartmentStore_5F_EventScript_MikeDecline
	call EventScript_ChooseMonForInGameTrade
	goto_if_ge VAR_0x8004, PARTY_SIZE, GoldenrodCity_DepartmentStore_5F_EventScript_MikeDecline
	call EventScript_GetInGameTradeSpecies
	goto_if_ne VAR_RESULT, VAR_0x8009, GoldenrodCity_DepartmentStore_5F_EventScript_MikeNotRequestedMon
	call EventScript_DoInGameTrade
	msgbox Trade_Text_HeyThanks
	setflag FLAG_DID_MUSCLE_TRADE
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_MikeDecline::
	msgbox Trade_Text_AwwOhWell
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_MikeNotRequestedMon::
	bufferspeciesname STR_VAR_1, VAR_0x8009
	msgbox Trade_Text_WhatThatsNoMon
	release
	end

GoldenrodCity_DepartmentStore_5F_EventScript_MikeAlreadyTraded::
	msgbox Trade_Text_IsntMyOldMonGreat
	release
	end
