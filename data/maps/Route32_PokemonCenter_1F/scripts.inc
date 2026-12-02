Route32_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Route32_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

Route32_PokemonCenter_1F_OnTransition::
	setrespawn HEAL_LOCATION_ROUTE32
	end

Route32_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse
	release
	end

Route32_PokemonCenter_1F_EventScript_Fisher::
	msgbox Route32_PokemonCenter_1F_Text_FishingOffThePier, MSGBOX_NPC
	end

Route32_PokemonCenter_1F_EventScript_CooltrainerF::
	msgbox Route32_PokemonCenter_1F_Text_UnionCaveIsLong, MSGBOX_NPC
	end
