BlackthornCity_EmysHouse_MapScripts::
	.byte 0

@ Emy trades her BAGON DORIS for a DRATINI (Crystal: a DODRIO for a DRAGONAIR).
BlackthornCity_EmysHouse_EventScript_Emy::
	lock
	faceplayer
	setvar VAR_0x8008, INGAME_TRADE_BAGON
	call EventScript_GetInGameTradeSpeciesInfo
	goto_if_set FLAG_DID_DORIS_TRADE, BlackthornCity_EmysHouse_EventScript_EmyAlreadyTraded
	msgbox Trade_Text_LookingForMonWannaTradeForMon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackthornCity_EmysHouse_EventScript_EmyDecline
	call EventScript_ChooseMonForInGameTrade
	goto_if_ge VAR_0x8004, PARTY_SIZE, BlackthornCity_EmysHouse_EventScript_EmyDecline
	call EventScript_GetInGameTradeSpecies
	goto_if_ne VAR_RESULT, VAR_0x8009, BlackthornCity_EmysHouse_EventScript_EmyNotRequested
	call EventScript_DoInGameTrade
	msgbox Trade_Text_HeyThanks
	setflag FLAG_DID_DORIS_TRADE
	release
	end

BlackthornCity_EmysHouse_EventScript_EmyDecline::
	msgbox Trade_Text_AwwOhWell
	release
	end

BlackthornCity_EmysHouse_EventScript_EmyNotRequested::
	bufferspeciesname STR_VAR_1, VAR_0x8009
	msgbox Trade_Text_WhatThatsNoMon
	release
	end

BlackthornCity_EmysHouse_EventScript_EmyAlreadyTraded::
	msgbox Trade_Text_IsntMyOldMonGreat
	release
	end
