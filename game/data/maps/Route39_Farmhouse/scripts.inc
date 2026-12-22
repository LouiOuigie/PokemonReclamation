Route39_Farmhouse_MapScripts::
	.byte 0

@ Before MILTANK is healed he tells you to feed her BERRIES; after, he sells MOOMOO MILK at ¥500.
Route39_Farmhouse_EventScript_DairyFarmer::
	lock
	faceplayer
	goto_if_set FLAG_HEALED_MOOMOO, Route39_Farmhouse_EventScript_DairyFarmerSellMilk
	msgbox Route39_Farmhouse_Text_SickCow
	setflag FLAG_TALKED_TO_FARMER_ABOUT_MOOMOO
	release
	end

Route39_Farmhouse_EventScript_DairyFarmerSellMilk::
	showmoneybox 0, 0
	msgbox Route39_Farmhouse_Text_BuyMilk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route39_Farmhouse_EventScript_DairyFarmerNoSale
	checkmoney 500
	goto_if_eq VAR_RESULT, FALSE, Route39_Farmhouse_EventScript_DairyFarmerNoMoney
	checkitemspace ITEM_MOOMOO_MILK
	goto_if_eq VAR_RESULT, FALSE, Route39_Farmhouse_EventScript_DairyFarmerNoRoom
	removemoney 500
	updatemoneybox
	playse SE_SHOP
	giveitem ITEM_MOOMOO_MILK
	msgbox Route39_Farmhouse_Text_GotMilk
	hidemoneybox
	release
	end

Route39_Farmhouse_EventScript_DairyFarmerNoSale::
	msgbox Route39_Farmhouse_Text_NoSale
	hidemoneybox
	release
	end

Route39_Farmhouse_EventScript_DairyFarmerNoMoney::
	msgbox Route39_Farmhouse_Text_NoMoney
	hidemoneybox
	release
	end

Route39_Farmhouse_EventScript_DairyFarmerNoRoom::
	msgbox Route39_Farmhouse_Text_NoRoom
	hidemoneybox
	release
	end

@ Crystal's TM13 SNORE isn't a TM in FireRed: she gives TM44 REST (the project owner's choice).
Route39_Farmhouse_EventScript_FarmerWife::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM44_FROM_MOOMOO_FARM, Route39_Farmhouse_EventScript_FarmerWifeRest
	goto_if_set FLAG_HEALED_MOOMOO, Route39_Farmhouse_EventScript_FarmerWifeGive
	msgbox Route39_Farmhouse_Text_InTrouble
	release
	end

Route39_Farmhouse_EventScript_FarmerWifeGive::
	msgbox Route39_Farmhouse_Text_Healed
	checkitemspace ITEM_TM44
	goto_if_eq VAR_RESULT, FALSE, EventScript_BagIsFull
	giveitem ITEM_TM44
	setflag FLAG_GOT_TM44_FROM_MOOMOO_FARM
Route39_Farmhouse_EventScript_FarmerWifeRest::
	msgbox Route39_Farmhouse_Text_RestSpeech
	release
	end
