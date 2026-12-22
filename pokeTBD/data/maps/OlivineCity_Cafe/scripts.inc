OlivineCity_Cafe_MapScripts::
	.byte 0

OlivineCity_Cafe_EventScript_StrengthSailor::
	lock
	faceplayer
	goto_if_set FLAG_GOT_HM04_IN_OLIVINE_CAFE, OlivineCity_Cafe_EventScript_StrengthSailorGot
	msgbox OlivineCity_Cafe_Text_StrengthSailor
	checkitemspace ITEM_HM04
	goto_if_eq VAR_RESULT, FALSE, EventScript_BagIsFull
	giveitem ITEM_HM04
	setflag FLAG_GOT_HM04_IN_OLIVINE_CAFE
OlivineCity_Cafe_EventScript_StrengthSailorGot::
	msgbox OlivineCity_Cafe_Text_GotStrength
	release
	end

OlivineCity_Cafe_EventScript_FishingGuru::
	msgbox OlivineCity_Cafe_Text_FishingGuru, MSGBOX_NPC
	end

OlivineCity_Cafe_EventScript_Sailor::
	msgbox OlivineCity_Cafe_Text_Sailor, MSGBOX_NPC
	end
