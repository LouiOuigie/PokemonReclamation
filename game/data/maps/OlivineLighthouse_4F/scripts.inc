OlivineLighthouse_4F_MapScripts::
	.byte 0

OlivineLighthouse_4F_EventScript_Fall8_3::
	lockall
	delay 20
	applymovement LOCALID_PLAYER, Movement_SetInvisible
	waitmovement 0
	playse SE_FALL
	delay 60
	warphole MAP_OLIVINE_LIGHTHOUSE_3F
	waitstate
	end

OlivineLighthouse_4F_EventScript_Fall9_3::
	lockall
	delay 20
	applymovement LOCALID_PLAYER, Movement_SetInvisible
	waitmovement 0
	playse SE_FALL
	delay 60
	warphole MAP_OLIVINE_LIGHTHOUSE_3F
	waitstate
	end

OlivineLighthouse_4F_EventScript_Fall16_9::
	lockall
	delay 20
	applymovement LOCALID_PLAYER, Movement_SetInvisible
	waitmovement 0
	playse SE_FALL
	delay 60
	warphole MAP_OLIVINE_LIGHTHOUSE_3F
	waitstate
	end

OlivineLighthouse_4F_EventScript_Fall17_9::
	lockall
	delay 20
	applymovement LOCALID_PLAYER, Movement_SetInvisible
	waitmovement 0
	playse SE_FALL
	delay 60
	warphole MAP_OLIVINE_LIGHTHOUSE_3F
	waitstate
	end

OlivineLighthouse_4F_EventScript_Kent::
	trainerbattle_single TRAINER_SAILOR_KENT, OlivineLighthouse_4F_Text_KentIntro, OlivineLighthouse_4F_Text_KentDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, OlivineLighthouse_4F_EventScript_KentRematch
	msgbox OlivineLighthouse_4F_Text_KentPostBattle, MSGBOX_AUTOCLOSE
	end

OlivineLighthouse_4F_EventScript_KentRematch::
	trainerbattle_rematch TRAINER_SAILOR_KENT, OlivineLighthouse_4F_Text_KentIntro, OlivineLighthouse_4F_Text_KentDefeat
	msgbox OlivineLighthouse_4F_Text_KentPostBattle, MSGBOX_AUTOCLOSE
	end

OlivineLighthouse_4F_EventScript_Connie::
	trainerbattle_single TRAINER_LASS_CONNIE, OlivineLighthouse_4F_Text_ConnieIntro, OlivineLighthouse_4F_Text_ConnieDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, OlivineLighthouse_4F_EventScript_ConnieRematch
	msgbox OlivineLighthouse_4F_Text_ConniePostBattle, MSGBOX_AUTOCLOSE
	end

OlivineLighthouse_4F_EventScript_ConnieRematch::
	trainerbattle_rematch TRAINER_LASS_CONNIE, OlivineLighthouse_4F_Text_ConnieIntro, OlivineLighthouse_4F_Text_ConnieDefeat
	msgbox OlivineLighthouse_4F_Text_ConniePostBattle, MSGBOX_AUTOCLOSE
	end
