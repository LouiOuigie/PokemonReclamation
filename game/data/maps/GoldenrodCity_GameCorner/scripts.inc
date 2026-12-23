GoldenrodCity_GameCorner_MapScripts::
	.byte 0

GoldenrodCity_GameCorner_EventScript_CoinsClerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	showmoneybox 0, 0
	showcoinsbox 0, 5
	message GoldenrodCity_GameCorner_Text_CoinsClerk
	goto CeladonCity_GameCorner_EventScript_SellCoins
	end

GoldenrodCity_GameCorner_EventScript_Pharmacist::
	msgbox GoldenrodCity_GameCorner_Text_Pharmacist, MSGBOX_NPC
	end

GoldenrodCity_GameCorner_EventScript_PokefanM::
	msgbox GoldenrodCity_GameCorner_Text_PokefanM, MSGBOX_NPC
	end

GoldenrodCity_GameCorner_EventScript_CooltrainerM::
	msgbox GoldenrodCity_GameCorner_Text_CooltrainerM, MSGBOX_NPC
	end

GoldenrodCity_GameCorner_EventScript_CooltrainerF::
	msgbox GoldenrodCity_GameCorner_Text_CooltrainerF, MSGBOX_NPC
	end

GoldenrodCity_GameCorner_EventScript_Gentleman::
	msgbox GoldenrodCity_GameCorner_Text_Gentleman, MSGBOX_NPC
	end

GoldenrodCity_GameCorner_EventScript_CoinCaseMan::
	lock
	faceplayer
	goto_if_set FLAG_GOT_COIN_CASE, GoldenrodCity_GameCorner_EventScript_CoinCaseManDone
	msgbox GoldenrodCity_GameCorner_Text_CoinCaseManOffer
	checkitemspace ITEM_COIN_CASE
	goto_if_eq VAR_RESULT, FALSE, GoldenrodCity_GameCorner_EventScript_CoinCaseManDone
	giveitem ITEM_COIN_CASE
	setflag FLAG_GOT_COIN_CASE
GoldenrodCity_GameCorner_EventScript_CoinCaseManDone::
	msgbox GoldenrodCity_GameCorner_Text_CoinCaseManDone
	release
	end

GoldenrodCity_GameCorner_EventScript_TMPrizes::
	lock
	faceplayer
	goto_if_unset FLAG_GOT_COIN_CASE, GoldenrodCity_GameCorner_EventScript_NoCoinCase
	showcoinsbox 0, 0
	msgbox GoldenrodCity_GameCorner_Text_PrizeIntro
GoldenrodCity_GameCorner_EventScript_ChooseTM::
	message GoldenrodCity_GameCorner_Text_WhichPrize
	waitmessage
	multichoice 11, 0, MULTICHOICE_GOLDENROD_TM_PRIZES, FALSE
	switch VAR_RESULT
	case 0, GoldenrodCity_GameCorner_EventScript_TM25
	case 1, GoldenrodCity_GameCorner_EventScript_TM14
	case 2, GoldenrodCity_GameCorner_EventScript_TM38
	goto GoldenrodCity_GameCorner_EventScript_Quit
	end

GoldenrodCity_GameCorner_EventScript_TM25::
	setvar VAR_TEMP_1, ITEM_TM25
	goto GoldenrodCity_GameCorner_EventScript_ConfirmTM
GoldenrodCity_GameCorner_EventScript_TM14::
	setvar VAR_TEMP_1, ITEM_TM14
	goto GoldenrodCity_GameCorner_EventScript_ConfirmTM
GoldenrodCity_GameCorner_EventScript_TM38::
	setvar VAR_TEMP_1, ITEM_TM38
GoldenrodCity_GameCorner_EventScript_ConfirmTM::
	bufferitemname STR_VAR_1, VAR_TEMP_1
	msgbox GoldenrodCity_GameCorner_Text_ConfirmPrize, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, GoldenrodCity_GameCorner_EventScript_Quit
	checkcoins VAR_RESULT
	goto_if_lt VAR_RESULT, 5500, GoldenrodCity_GameCorner_EventScript_NeedMoreCoins
	checkitemspace VAR_TEMP_1
	goto_if_eq VAR_RESULT, FALSE, GoldenrodCity_GameCorner_EventScript_NoRoom
	removecoins 5500
	updatecoinsbox 0, 0
	playse SE_SHOP
	giveitem VAR_TEMP_1
	goto GoldenrodCity_GameCorner_EventScript_ChooseTM
	end

GoldenrodCity_GameCorner_EventScript_MonPrizes::
	lock
	faceplayer
	goto_if_unset FLAG_GOT_COIN_CASE, GoldenrodCity_GameCorner_EventScript_NoCoinCase
	showcoinsbox 0, 0
	msgbox GoldenrodCity_GameCorner_Text_PrizeIntro
	message GoldenrodCity_GameCorner_Text_WhichPrize
	waitmessage
	multichoice 11, 0, MULTICHOICE_GOLDENROD_MON_PRIZES, FALSE
	switch VAR_RESULT
	case 0, GoldenrodCity_GameCorner_EventScript_Abra
	case 1, GoldenrodCity_GameCorner_EventScript_Cubone
	case 2, GoldenrodCity_GameCorner_EventScript_Wobbuffet
	case 3, GoldenrodCity_GameCorner_EventScript_Larvitar
	goto GoldenrodCity_GameCorner_EventScript_Quit
	end

@ Crystal's levels (5, 15, 15) plus the Goldenrod gift rise of +7.
GoldenrodCity_GameCorner_EventScript_Abra::
	setvar VAR_TEMP_1, SPECIES_ABRA
	setvar VAR_TEMP_2, 100
	setvar VAR_TEMP_3, 12
	goto GoldenrodCity_GameCorner_EventScript_ConfirmMon
GoldenrodCity_GameCorner_EventScript_Cubone::
	setvar VAR_TEMP_1, SPECIES_CUBONE
	setvar VAR_TEMP_2, 800
	setvar VAR_TEMP_3, 22
	goto GoldenrodCity_GameCorner_EventScript_ConfirmMon
GoldenrodCity_GameCorner_EventScript_Wobbuffet::
	setvar VAR_TEMP_1, SPECIES_WOBBUFFET
	setvar VAR_TEMP_2, 1500
	setvar VAR_TEMP_3, 22
	goto GoldenrodCity_GameCorner_EventScript_ConfirmMon
@ Not in Crystal (the project owner's choice): priced as CELADON's DRATINI.
GoldenrodCity_GameCorner_EventScript_Larvitar::
	setvar VAR_TEMP_1, SPECIES_LARVITAR
	setvar VAR_TEMP_2, 2800
	setvar VAR_TEMP_3, 22
GoldenrodCity_GameCorner_EventScript_ConfirmMon::
	bufferspeciesname STR_VAR_1, VAR_TEMP_1
	msgbox GoldenrodCity_GameCorner_Text_ConfirmPrize, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, GoldenrodCity_GameCorner_EventScript_Quit
	checkcoins VAR_RESULT
	goto_if_lt VAR_RESULT, VAR_TEMP_2, GoldenrodCity_GameCorner_EventScript_NeedMoreCoins
	call_if_eq VAR_TEMP_1, SPECIES_ABRA, GoldenrodCity_GameCorner_EventScript_GiveAbra
	call_if_eq VAR_TEMP_1, SPECIES_CUBONE, GoldenrodCity_GameCorner_EventScript_GiveCubone
	call_if_eq VAR_TEMP_1, SPECIES_WOBBUFFET, GoldenrodCity_GameCorner_EventScript_GiveWobbuffet
	call_if_eq VAR_TEMP_1, SPECIES_LARVITAR, GoldenrodCity_GameCorner_EventScript_GiveLarvitar
	goto_if_eq VAR_RESULT, 2, GoldenrodCity_GameCorner_EventScript_NoRoom
	removecoins VAR_TEMP_2
	updatecoinsbox 0, 0
	playfanfare MUS_LEVEL_UP
	msgbox GoldenrodCity_GameCorner_Text_HereYouGo
	waitfanfare
	goto GoldenrodCity_GameCorner_EventScript_Quit
	end

GoldenrodCity_GameCorner_EventScript_GiveAbra::
	givemon SPECIES_ABRA, 12
	return
GoldenrodCity_GameCorner_EventScript_GiveCubone::
	givemon SPECIES_CUBONE, 22
	return
GoldenrodCity_GameCorner_EventScript_GiveWobbuffet::
	givemon SPECIES_WOBBUFFET, 22
	return
GoldenrodCity_GameCorner_EventScript_GiveLarvitar::
	givemon SPECIES_LARVITAR, 22
	return

GoldenrodCity_GameCorner_EventScript_NeedMoreCoins::
	msgbox GoldenrodCity_GameCorner_Text_NeedMoreCoins
	goto GoldenrodCity_GameCorner_EventScript_Quit
GoldenrodCity_GameCorner_EventScript_NoRoom::
	msgbox GoldenrodCity_GameCorner_Text_NoRoom
GoldenrodCity_GameCorner_EventScript_Quit::
	msgbox GoldenrodCity_GameCorner_Text_Quit
	hidecoinsbox 0, 0
	release
	end

GoldenrodCity_GameCorner_EventScript_NoCoinCase::
	msgbox GoldenrodCity_GameCorner_Text_NoCoinCase
	release
	end
