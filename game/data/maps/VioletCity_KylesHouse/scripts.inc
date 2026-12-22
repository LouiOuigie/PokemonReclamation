VioletCity_KylesHouse_MapScripts::
	.byte 0

VioletCity_KylesHouse_EventScript_Man::
	msgbox VioletCity_KylesHouse_Text_TradedMonGrowsQuickly, MSGBOX_NPC
	end

@ Kyle trades his PHANPY TRUNKS for a BELLSPROUT (the project owner's choice; Crystal's is an ONIX).
VioletCity_KylesHouse_EventScript_Kyle::
	lock
	faceplayer
	setvar VAR_0x8008, INGAME_TRADE_PHANPY
	call EventScript_GetInGameTradeSpeciesInfo
	goto_if_set FLAG_DID_TRUNKS_TRADE, VioletCity_KylesHouse_EventScript_AlreadyTraded
	msgbox Trade_Text_LookingForMonWannaTradeForMon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, VioletCity_KylesHouse_EventScript_DeclineTrade
	call EventScript_ChooseMonForInGameTrade
	goto_if_ge VAR_0x8004, PARTY_SIZE, VioletCity_KylesHouse_EventScript_DeclineTrade
	call EventScript_GetInGameTradeSpecies
	goto_if_ne VAR_RESULT, VAR_0x8009, VioletCity_KylesHouse_EventScript_NotRequestedMon
	call EventScript_DoInGameTrade
	msgbox Trade_Text_HeyThanks
	setflag FLAG_DID_TRUNKS_TRADE
	release
	end

VioletCity_KylesHouse_EventScript_DeclineTrade::
	msgbox Trade_Text_AwwOhWell
	release
	end

VioletCity_KylesHouse_EventScript_NotRequestedMon::
	bufferspeciesname STR_VAR_1, VAR_0x8009
	msgbox Trade_Text_WhatThatsNoMon
	release
	end

VioletCity_KylesHouse_EventScript_AlreadyTraded::
	msgbox Trade_Text_IsntMyOldMonGreat
	release
	end
