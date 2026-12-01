Route30_MapScripts::
	.byte 0

Route30_EventScript_Youngster::
	msgbox Route30_Text_MrPokemonsHouseFartherAhead, MSGBOX_NPC
	end

Route30_EventScript_CooltrainerF::
	msgbox Route30_Text_NotATrainer, MSGBOX_NPC
	end

Route30_EventScript_RouteSign::
	msgbox Route30_Text_RouteSign, MSGBOX_SIGN
	end

Route30_EventScript_DirectionsSign::
	msgbox Route30_Text_DirectionsSign, MSGBOX_SIGN
	end

Route30_EventScript_MrPokemonsHouseSign::
	msgbox Route30_Text_MrPokemonsHouseSign, MSGBOX_SIGN
	end

Route30_EventScript_TrainerTips::
	msgbox Route30_Text_TrainerTips, MSGBOX_SIGN
	end

Route30_EventScript_FruitTree::
	msgbox Route30_Text_FruitTree, MSGBOX_SIGN
	end

Route30_EventScript_Joey::
	trainerbattle_single TRAINER_YOUNGSTER_JOEY_ROUTE30, Route30_Text_JoeyIntro, Route30_Text_JoeyDefeat
	msgbox Route30_Text_JoeyPostBattle, MSGBOX_AUTOCLOSE
	end

Route30_EventScript_Mikey::
	trainerbattle_single TRAINER_YOUNGSTER_MIKEY, Route30_Text_MikeyIntro, Route30_Text_MikeyDefeat
	msgbox Route30_Text_MikeyPostBattle, MSGBOX_AUTOCLOSE
	end

Route30_EventScript_Don::
	trainerbattle_single TRAINER_BUG_CATCHER_DON, Route30_Text_DonIntro, Route30_Text_DonDefeat
	msgbox Route30_Text_DonPostBattle, MSGBOX_AUTOCLOSE
	end

Route30_EventScript_BerryHouseMailbox::
	msgbox Route30_Text_BerryHouseMailbox, MSGBOX_SIGN
	end
