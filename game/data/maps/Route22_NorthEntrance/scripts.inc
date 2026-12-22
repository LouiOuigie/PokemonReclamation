Route22_NorthEntrance_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, Route22_NorthEntrance_OnLoad
	.byte 0

@ Pokémon Reclamation: the west doorway leads to JOHTO's League gate, and through it to ROUTE 28 and MT. SILVER
@ (tools/gen/victoryroad.py, gen_kanto_league_gate). Until KANTO is open again there is wall there, as in FireRed.
Route22_NorthEntrance_OnLoad::
	goto_if_eq VAR_KANTO_OPEN, 1, Route22_NorthEntrance_EventScript_WestDoorOpen
	setmetatile 0, 5, 0x008, 1
	setmetatile 0, 6, 0x008, 1
	setmetatile 0, 7, 0x008, 1
	setmetatile 1, 5, 0x282, 0
	setmetatile 1, 6, 0x282, 0
	setmetatile 1, 7, 0x282, 0
	end

Route22_NorthEntrance_EventScript_WestDoorOpen::
	end

Route22_NorthEntrance_EventScript_BoulderBadgeGuard::
	lock
	faceplayer
	setvar VAR_TEMP_1, 1
	bufferstdstring STR_VAR_1, STDSTRING_BOULDER_BADGE
	goto Route22_NorthEntrance_EventScript_BadgeGuard
	end

Route22_NorthEntrance_EventScript_BoulderBadgeGuardTrigger::
	lockall
	setvar VAR_TEMP_1, 1
	setvar VAR_0x8009, 1
	bufferstdstring STR_VAR_1, STDSTRING_BOULDER_BADGE
	goto Route23_EventScript_BadgeGuardTrigger
	end
