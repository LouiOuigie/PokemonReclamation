OlivineCity_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, OlivineCity_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

OlivineCity_PokemonCenter_1F_OnTransition::
	setrespawn HEAL_LOCATION_OLIVINE_CITY
	end

OlivineCity_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse
	release
	end

OlivineCity_PokemonCenter_1F_EventScript_Fisher::
	msgbox OlivineCity_PokemonCenter_1F_Text_Fisher, MSGBOX_NPC
	end

OlivineCity_PokemonCenter_1F_EventScript_Teacher::
	msgbox OlivineCity_PokemonCenter_1F_Text_Teacher, MSGBOX_NPC
	end
