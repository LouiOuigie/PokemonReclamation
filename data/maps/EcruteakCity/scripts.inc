EcruteakCity_MapScripts::
	.byte 0

EcruteakCity_EventScript_Gramps1::
	msgbox EcruteakCity_Text_Gramps1, MSGBOX_NPC
	end

EcruteakCity_EventScript_Gramps2::
	msgbox EcruteakCity_Text_Gramps2, MSGBOX_NPC
	end

EcruteakCity_EventScript_Lass1::
	msgbox EcruteakCity_Text_Lass1, MSGBOX_NPC
	end

EcruteakCity_EventScript_Lass2::
	goto_if_set FLAG_RELEASED_THE_BEASTS, EcruteakCity_EventScript_Lass2Beasts
	msgbox EcruteakCity_Text_Lass2, MSGBOX_NPC
	end

EcruteakCity_EventScript_Lass2Beasts::
	msgbox EcruteakCity_Text_Lass2_ReleasedBeasts, MSGBOX_NPC
	end

EcruteakCity_EventScript_Fisher::
	msgbox EcruteakCity_Text_Fisher, MSGBOX_NPC
	end

EcruteakCity_EventScript_Youngster::
	msgbox EcruteakCity_Text_Youngster, MSGBOX_NPC
	end

EcruteakCity_EventScript_Gramps3::
	msgbox EcruteakCity_Text_Gramps3, MSGBOX_NPC
	end

EcruteakCity_EventScript_CitySign::
	msgbox EcruteakCity_Text_Sign, MSGBOX_SIGN
	end

EcruteakCity_EventScript_TinTowerSign::
	msgbox EcruteakCity_Text_TinTowerSign, MSGBOX_SIGN
	end

EcruteakCity_EventScript_GymSign::
	msgbox EcruteakCity_Text_EcruteakGymSign, MSGBOX_SIGN
	end

EcruteakCity_EventScript_DanceTheaterSign::
	msgbox EcruteakCity_Text_EcruteakDanceTheaterSign, MSGBOX_SIGN
	end

EcruteakCity_EventScript_BurnedTowerSign::
	msgbox EcruteakCity_Text_BurnedTowerSign, MSGBOX_SIGN
	end

@ Routes 38 and 42 are not built yet: their gates are closed.
EcruteakCity_EventScript_Route42Closed::
	msgbox EcruteakCity_Text_Route42Closed, MSGBOX_SIGN
	end

@ The TIN TOWER is not built yet.
EcruteakCity_EventScript_TinTowerDoor::
	msgbox EcruteakCity_Text_TinTowerDoor, MSGBOX_SIGN
	end
