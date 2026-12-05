OlivineLighthouse_6F_MapScripts::
	.byte 0

OlivineLighthouse_6F_EventScript_Fall16_5::
	lockall
	playse SE_FALL
	waitse
	warp MAP_OLIVINE_LIGHTHOUSE_5F, 16, 5
	waitstate
	releaseall
	end

OlivineLighthouse_6F_EventScript_Fall17_5::
	lockall
	playse SE_FALL
	waitse
	warp MAP_OLIVINE_LIGHTHOUSE_5F, 17, 5
	waitstate
	releaseall
	end

@ Jasmine stays by AMPHY until the player brings medicine from CIANWOOD (not built yet).
OlivineLighthouse_6F_EventScript_Jasmine::
	lock
	faceplayer
	goto_if_set FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS, OlivineLighthouse_6F_EventScript_JasmineExplained
	msgbox OlivineLighthouse_6F_Text_CianwoodPharmacy
	setflag FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS
OlivineLighthouse_6F_EventScript_JasmineExplained::
	msgbox OlivineLighthouse_6F_Text_GetSomeMedicine
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

OlivineLighthouse_6F_EventScript_Amphy::
	lock
	msgbox OlivineLighthouse_6F_Text_PalPaloo
	playmoncry SPECIES_AMPHAROS, CRY_MODE_WEAK
	waitmoncry
	msgbox OlivineLighthouse_6F_Text_BreathingLabored
	release
	end
