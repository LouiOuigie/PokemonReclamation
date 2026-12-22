CianwoodCity_PhotoStudio_MapScripts::
	.byte 0

@ The photographer trades his CHINCHOU FLASH for a TENTACOOL (the project owner's choice; in Crystal
@ he takes a picture for the Game Boy Printer).
CianwoodCity_PhotoStudio_EventScript_Photographer::
	lock
	faceplayer
	setvar VAR_0x8008, INGAME_TRADE_CHINCHOU
	call EventScript_GetInGameTradeSpeciesInfo
	goto_if_set FLAG_DID_CHINCHOU_TRADE, CianwoodCity_PhotoStudio_EventScript_AlreadyTraded
	msgbox CianwoodCity_PhotoStudio_Text_Photographer, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CianwoodCity_PhotoStudio_EventScript_DeclineTrade
	call EventScript_ChooseMonForInGameTrade
	goto_if_ge VAR_0x8004, PARTY_SIZE, CianwoodCity_PhotoStudio_EventScript_DeclineTrade
	call EventScript_GetInGameTradeSpecies
	goto_if_ne VAR_RESULT, VAR_0x8009, CianwoodCity_PhotoStudio_EventScript_NotRequestedMon
	call EventScript_DoInGameTrade
	msgbox CianwoodCity_PhotoStudio_Text_Thanks
	setflag FLAG_DID_CHINCHOU_TRADE
	release
	end

CianwoodCity_PhotoStudio_EventScript_DeclineTrade::
	msgbox CianwoodCity_PhotoStudio_Text_Decline
	release
	end

CianwoodCity_PhotoStudio_EventScript_NotRequestedMon::
	bufferspeciesname STR_VAR_1, VAR_0x8009
	msgbox Trade_Text_WhatThatsNoMon
	release
	end

CianwoodCity_PhotoStudio_EventScript_AlreadyTraded::
	msgbox CianwoodCity_PhotoStudio_Text_AlreadyTraded
	release
	end
