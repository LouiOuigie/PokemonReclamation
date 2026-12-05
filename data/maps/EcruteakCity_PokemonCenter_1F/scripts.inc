EcruteakCity_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, EcruteakCity_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

EcruteakCity_PokemonCenter_1F_OnTransition::
	setrespawn HEAL_LOCATION_ECRUTEAK_CITY
	end

EcruteakCity_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse
	release
	end

@ BILL is waiting here (in Crystal he finished the TIME CAPSULE). Talking to him sends him home
@ to GOLDENROD, where he gives the player an EEVEE (GoldenrodCity_BillsFamilysHouse).
EcruteakCity_PokemonCenter_1F_EventScript_Bill::
	lock
	faceplayer
	msgbox EcruteakCity_PokemonCenter_1F_Text_Bill
	closemessage
	playse SE_EXIT
	removeobject LOCALID_ECRUTEAK_BILL
	setflag FLAG_MET_BILL_IN_ECRUTEAK
	waitse
	release
	end

EcruteakCity_PokemonCenter_1F_EventScript_PokefanM::
	msgbox EcruteakCity_PokemonCenter_1F_Text_PokefanM, MSGBOX_NPC
	end

EcruteakCity_PokemonCenter_1F_EventScript_CooltrainerF::
	msgbox EcruteakCity_PokemonCenter_1F_Text_CooltrainerF, MSGBOX_NPC
	end

EcruteakCity_PokemonCenter_1F_EventScript_GymGuide::
	msgbox EcruteakCity_PokemonCenter_1F_Text_GymGuide, MSGBOX_NPC
	end
