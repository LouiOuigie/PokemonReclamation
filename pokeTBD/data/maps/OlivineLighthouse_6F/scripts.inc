OlivineLighthouse_6F_MapScripts::
	.byte 0

OlivineLighthouse_6F_EventScript_Fall16_5::
	lockall
	delay 20
	applymovement LOCALID_PLAYER, Movement_SetInvisible
	waitmovement 0
	playse SE_FALL
	delay 60
	warphole MAP_OLIVINE_LIGHTHOUSE_5F
	waitstate
	end

OlivineLighthouse_6F_EventScript_Fall17_5::
	lockall
	delay 20
	applymovement LOCALID_PLAYER, Movement_SetInvisible
	waitmovement 0
	playse SE_FALL
	delay 60
	warphole MAP_OLIVINE_LIGHTHOUSE_5F
	waitstate
	end

@ Jasmine stays by AMPHY until the player brings the SECRETPOTION from Cianwood's Pharmacy;
@ then AMPHY is cured and she goes back to her Gym (a fade: Crystal walks her off).
OlivineLighthouse_6F_EventScript_Jasmine::
	lock
	faceplayer
	checkitem ITEM_SECRETPOTION
	goto_if_eq VAR_RESULT, TRUE, OlivineLighthouse_6F_EventScript_JasminePotion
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

OlivineLighthouse_6F_EventScript_JasminePotion::
	msgbox OlivineLighthouse_6F_Text_CureAmphy, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, OlivineLighthouse_6F_EventScript_JasmineRefused
	msgbox OlivineLighthouse_6F_Text_Handed
	removeitem ITEM_SECRETPOTION
	msgbox OlivineLighthouse_6F_Text_DontBeOffended
	closemessage
	applymovement LOCALID_OLIVINE_LIGHTHOUSE_JASMINE, Common_Movement_FaceRight
	applymovement LOCALID_OLIVINE_LIGHTHOUSE_AMPHY, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	playfanfare MUS_HEAL
	msgbox OlivineLighthouse_6F_Text_HowAreYouFeeling
	waitfanfare
	closemessage
	playmoncry SPECIES_AMPHAROS, CRY_MODE_NORMAL
	waitmoncry
	fadescreen FADE_TO_WHITE
	setflag FLAG_HEALED_AMPHY
	fadescreen FADE_FROM_WHITE
	msgbox OlivineLighthouse_6F_Text_PaluPalulu
	closemessage
	applymovement LOCALID_OLIVINE_LIGHTHOUSE_AMPHY, OlivineLighthouse_6F_Movement_AmphyHops
	waitmovement 0
	applymovement LOCALID_OLIVINE_LIGHTHOUSE_JASMINE, Common_Movement_FacePlayer
	waitmovement 0
	msgbox OlivineLighthouse_6F_Text_ThankYou
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_OLIVINE_LIGHTHOUSE_JASMINE
	setflag FLAG_HIDE_OLIVINE_LIGHTHOUSE_JASMINE
	clearflag FLAG_HIDE_OLIVINE_GYM_JASMINE
	fadescreen FADE_FROM_BLACK
	release
	end

OlivineLighthouse_6F_EventScript_JasmineRefused::
	msgbox OlivineLighthouse_6F_Text_ISee
	closemessage
	applymovement LOCALID_OLIVINE_LIGHTHOUSE_JASMINE, Common_Movement_FaceRight
	waitmovement 0
	msgbox OlivineLighthouse_6F_Text_HangOn
	release
	end

OlivineLighthouse_6F_Movement_AmphyHops::
	jump_in_place_left
	face_right
	jump_in_place_right
	face_left
	step_end

OlivineLighthouse_6F_EventScript_Amphy::
	lock
	goto_if_set FLAG_HEALED_AMPHY, OlivineLighthouse_6F_EventScript_AmphyHealed
	msgbox OlivineLighthouse_6F_Text_PalPaloo
	playmoncry SPECIES_AMPHAROS, CRY_MODE_WEAK
	waitmoncry
	msgbox OlivineLighthouse_6F_Text_BreathingLabored
	release
	end

OlivineLighthouse_6F_EventScript_AmphyHealed::
	faceplayer
	playmoncry SPECIES_AMPHAROS, CRY_MODE_NORMAL
	msgbox OlivineLighthouse_6F_Text_PaluPalulu
	waitmoncry
	release
	end
