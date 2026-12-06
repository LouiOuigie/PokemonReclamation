GoldenrodCity_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, GoldenrodCity_OnTransition
	.byte 0

GoldenrodCity_OnTransition::
	call RadioTower_EventScript_HidePeople
	end

GoldenrodCity_EventScript_StationSign::
	msgbox GoldenrodCity_Text_StationSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_RadioTowerSign::
	msgbox GoldenrodCity_Text_RadioTowerSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_DeptStoreSign::
	msgbox GoldenrodCity_Text_DeptStoreSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_GymSign::
	msgbox GoldenrodCity_Text_GymSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_CitySign::
	msgbox GoldenrodCity_Text_CitySign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_BikeShopSign::
	msgbox GoldenrodCity_Text_BikeShopSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_GameCornerSign::
	msgbox GoldenrodCity_Text_GameCornerSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_NameRaterSign::
	msgbox GoldenrodCity_Text_NameRaterSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_UndergroundSignNorth::
	msgbox GoldenrodCity_Text_UndergroundSignNorth, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_UndergroundSignSouth::
	msgbox GoldenrodCity_Text_UndergroundSignSouth, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_PokemonCenterSign::
	msgbox GoldenrodCity_Text_PokemonCenterSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_FlowerShopSign::
	msgbox GoldenrodCity_Text_FlowerShopSign, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_StationClosed::
	msgbox GoldenrodCity_Text_StationClosed, MSGBOX_SIGN
	end

GoldenrodCity_EventScript_PokefanM::
	msgbox GoldenrodCity_Text_PokefanM, MSGBOX_NPC
	end

GoldenrodCity_EventScript_Youngster1::
	msgbox GoldenrodCity_Text_Youngster1, MSGBOX_NPC
	end

GoldenrodCity_EventScript_CooltrainerF::
	msgbox GoldenrodCity_Text_CooltrainerF, MSGBOX_NPC
	end

GoldenrodCity_EventScript_Youngster2::
	msgbox GoldenrodCity_Text_Youngster2, MSGBOX_NPC
	end

GoldenrodCity_EventScript_Lass::
	msgbox GoldenrodCity_Text_Lass, MSGBOX_NPC
	end

GoldenrodCity_EventScript_Gramps::
	msgbox GoldenrodCity_Text_Gramps, MSGBOX_NPC
	end

GoldenrodCity_EventScript_TowerRocket::
	msgbox GoldenrodCity_Text_TowerRocket, MSGBOX_NPC
	end

GoldenrodCity_EventScript_NorthRocket::
	msgbox GoldenrodCity_Text_NorthRocket, MSGBOX_NPC
	end

GoldenrodCity_EventScript_SouthRocket::
	msgbox GoldenrodCity_Text_SouthRocket, MSGBOX_NPC
	end
