@ Pokémon Reclamation: shared Ruins of Alph chamber pieces.
	.set METATILE_RUINS_OF_ALPH_WALL_OPEN, 0x2E2
	.set METATILE_RUINS_OF_ALPH_FLOOR_HOLE, 0x2E1

RuinsOfAlph_EventScript_Tremor::
	setvar VAR_0x8004, 2  @ Vertical pan
	setvar VAR_0x8005, 0  @ Horizontal pan
	setvar VAR_0x8006, 6  @ Num shakes
	setvar VAR_0x8007, 3  @ Shake delay
	special ShakeScreen
	delay 30
	return

RuinsOfAlph_EventScript_BigTremor::
	setvar VAR_0x8004, 4
	setvar VAR_0x8005, 0
	setvar VAR_0x8006, 12
	setvar VAR_0x8007, 3
	special ShakeScreen
	delay 50
	return

RuinsOfAlph_EventScript_PlayerSurprised::
	playse SE_PIN
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	delay 20
	return

RuinsOfAlph_Text_WallHole::
	.string "There's a big hole in the wall!$"
