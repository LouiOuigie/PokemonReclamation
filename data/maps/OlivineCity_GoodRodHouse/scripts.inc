OlivineCity_GoodRodHouse_MapScripts::
	.byte 0

@ The GOOD ROD (Johto has no fishing tables yet: it bites only in Kanto for now).
OlivineCity_GoodRodHouse_EventScript_Guru::
	lock
	faceplayer
	goto_if_set FLAG_GOT_GOOD_ROD_IN_OLIVINE, OlivineCity_GoodRodHouse_EventScript_GuruHave
	msgbox OlivineCity_GoodRodHouse_Text_Offer, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, OlivineCity_GoodRodHouse_EventScript_GuruDontWant
	msgbox OlivineCity_GoodRodHouse_Text_Give
	checkitem ITEM_GOOD_ROD
	goto_if_eq VAR_RESULT, TRUE, OlivineCity_GoodRodHouse_EventScript_GuruOwned
	checkitemspace ITEM_GOOD_ROD
	goto_if_eq VAR_RESULT, FALSE, EventScript_BagIsFull
	giveitem ITEM_GOOD_ROD
OlivineCity_GoodRodHouse_EventScript_GuruOwned::
	setflag FLAG_GOT_GOOD_ROD_IN_OLIVINE
	msgbox OlivineCity_GoodRodHouse_Text_Gave
	release
	end

OlivineCity_GoodRodHouse_EventScript_GuruDontWant::
	msgbox OlivineCity_GoodRodHouse_Text_DontWant
	release
	end

OlivineCity_GoodRodHouse_EventScript_GuruHave::
	msgbox OlivineCity_GoodRodHouse_Text_Have
	release
	end
