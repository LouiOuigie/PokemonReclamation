OlivineCity_TimsHouse_MapScripts::
	.byte 0

@ Tim trades his VOLTORB VOLTY for a KRABBY, as in Crystal.
OlivineCity_TimsHouse_EventScript_Tim::
	lock
	faceplayer
	setvar VAR_0x8008, INGAME_TRADE_VOLTORB
	call EventScript_GetInGameTradeSpeciesInfo
	goto_if_set FLAG_DID_VOLTY_TRADE, OlivineCity_TimsHouse_EventScript_TimAlreadyTraded
	msgbox Trade_Text_LookingForMonWannaTradeForMon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, OlivineCity_TimsHouse_EventScript_TimDecline
	call EventScript_ChooseMonForInGameTrade
	goto_if_ge VAR_0x8004, PARTY_SIZE, OlivineCity_TimsHouse_EventScript_TimDecline
	call EventScript_GetInGameTradeSpecies
	goto_if_ne VAR_RESULT, VAR_0x8009, OlivineCity_TimsHouse_EventScript_TimNotRequested
	call EventScript_DoInGameTrade
	msgbox Trade_Text_HeyThanks
	setflag FLAG_DID_VOLTY_TRADE
	release
	end

OlivineCity_TimsHouse_EventScript_TimDecline::
	msgbox Trade_Text_AwwOhWell
	release
	end

OlivineCity_TimsHouse_EventScript_TimNotRequested::
	bufferspeciesname STR_VAR_1, VAR_0x8009
	msgbox Trade_Text_WhatThatsNoMon
	release
	end

OlivineCity_TimsHouse_EventScript_TimAlreadyTraded::
	msgbox Trade_Text_IsntMyOldMonGreat
	release
	end
