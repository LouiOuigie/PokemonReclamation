CianwoodCity_ManiasHouse_MapScripts::
	.byte 0

@ Mania asks the player to look after his SHUCKLE (Crystal's level 15, +10, holding a BERRY: an
@ ORAN BERRY). He doesn't come back for it yet.
CianwoodCity_ManiasHouse_EventScript_Mania::
	lock
	faceplayer
	goto_if_set FLAG_GOT_SHUCKLE_FROM_MANIA, CianwoodCity_ManiasHouse_EventScript_ManiaGiven
	msgbox CianwoodCity_ManiasHouse_Text_Ask, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CianwoodCity_ManiasHouse_EventScript_ManiaRefused
	getpartysize
	goto_if_eq VAR_RESULT, PARTY_SIZE, CianwoodCity_ManiasHouse_EventScript_ManiaPartyFull
	givemon SPECIES_SHUCKLE, 25, ITEM_ORAN_BERRY
	setflag FLAG_GOT_SHUCKLE_FROM_MANIA
	msgbox CianwoodCity_ManiasHouse_Text_TakeCare
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message CianwoodCity_ManiasHouse_Text_Got
	waitmessage
	waitfanfare
	waitbuttonpress
	release
	end

CianwoodCity_ManiasHouse_EventScript_ManiaGiven::
	msgbox CianwoodCity_ManiasHouse_Text_TakeCare
	release
	end

CianwoodCity_ManiasHouse_EventScript_ManiaPartyFull::
	msgbox CianwoodCity_ManiasHouse_Text_PartyFull
	release
	end

CianwoodCity_ManiasHouse_EventScript_ManiaRefused::
	msgbox CianwoodCity_ManiasHouse_Text_IfHeComesBack
	release
	end
