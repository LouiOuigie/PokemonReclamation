Route27_MapScripts::
	.byte 0

@ Crystal's fisherman, who tells every traveller that this is KANTO. The player is from KANTO, so his
@ speech ends differently. Crystal's triggers are the two shore cells (18,10) (19,10); FireRed runs
@ no trigger for the step off a surfing POKeMON onto land, so the cells around them have one too:
@ whichever way the player first steps from the shore, he comes over.
.macro route27_first_step name:req, movement
	.global Route27_EventScript_FirstStep\name
Route27_EventScript_FirstStep\name\():
	lockall
	applymovement LOCALID_ROUTE27_FISHER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	applymovement LOCALID_ROUTE27_FISHER, Common_Movement_ExclamationMark
	waitmovement 0
	.ifnb \movement
	applymovement LOCALID_ROUTE27_FISHER, \movement
	waitmovement 0
	.endif
	goto Route27_EventScript_FirstStep
.endm

	route27_first_step Shore18, Route27_Movement_FisherTwoLeft
	route27_first_step Shore19, Route27_Movement_FisherOneLeft
	route27_first_step East
	route27_first_step South18, Route27_Movement_FisherDownTwoLeft
	route27_first_step South19, Route27_Movement_FisherDownLeft

Route27_EventScript_FirstStep::
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	msgbox Route27_Text_FisherHey
	msgbox Route27_Text_Fisher
	setvar VAR_MAP_SCENE_ROUTE27, 1
	releaseall
	end

Route27_Movement_FisherTwoLeft:
	walk_left
Route27_Movement_FisherOneLeft:
	walk_left
	step_end

Route27_Movement_FisherDownTwoLeft:
	walk_down
	walk_left
	walk_left
	step_end

Route27_Movement_FisherDownLeft:
	walk_down
	walk_left
	step_end

Route27_EventScript_Fisher::
	msgbox Route27_Text_Fisher, MSGBOX_NPC
	end

@ Crystal's trainers at Crystal's +19, evolved where the level allows (ADR 0004); MEGAN keeps her
@ BULBASAUR and IVYSAUR, which her speech is about. JOSE and REENA, Crystal's phone rematches, are
@ VS Seeker rematches here.
Route27_EventScript_Gilbert::
	trainerbattle_single TRAINER_PSYCHIC_GILBERT, Route27_Text_GilbertIntro, Route27_Text_GilbertDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route27_EventScript_GilbertRematch
	msgbox Route27_Text_GilbertPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_GilbertRematch::
	trainerbattle_rematch TRAINER_PSYCHIC_GILBERT, Route27_Text_GilbertIntro, Route27_Text_GilbertDefeat
	msgbox Route27_Text_GilbertPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_Jose::
	trainerbattle_single TRAINER_BIRD_KEEPER_JOSE, Route27_Text_JoseIntro, Route27_Text_JoseDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route27_EventScript_JoseRematch
	msgbox Route27_Text_JosePostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_JoseRematch::
	trainerbattle_rematch TRAINER_BIRD_KEEPER_JOSE, Route27_Text_JoseIntro, Route27_Text_JoseDefeat
	msgbox Route27_Text_JosePostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_Blake::
	trainerbattle_single TRAINER_COOLTRAINER_BLAKE, Route27_Text_BlakeIntro, Route27_Text_BlakeDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route27_EventScript_BlakeRematch
	msgbox Route27_Text_BlakePostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_BlakeRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_BLAKE, Route27_Text_BlakeIntro, Route27_Text_BlakeDefeat
	msgbox Route27_Text_BlakePostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_Brian::
	trainerbattle_single TRAINER_COOLTRAINER_BRIAN, Route27_Text_BrianIntro, Route27_Text_BrianDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route27_EventScript_BrianRematch
	msgbox Route27_Text_BrianPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_BrianRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_BRIAN, Route27_Text_BrianIntro, Route27_Text_BrianDefeat
	msgbox Route27_Text_BrianPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_Reena::
	trainerbattle_single TRAINER_COOLTRAINER_REENA, Route27_Text_ReenaIntro, Route27_Text_ReenaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route27_EventScript_ReenaRematch
	msgbox Route27_Text_ReenaPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_ReenaRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_REENA, Route27_Text_ReenaIntro, Route27_Text_ReenaDefeat
	msgbox Route27_Text_ReenaPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_Megan::
	trainerbattle_single TRAINER_COOLTRAINER_MEGAN, Route27_Text_MeganIntro, Route27_Text_MeganDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route27_EventScript_MeganRematch
	msgbox Route27_Text_MeganPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_MeganRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_MEGAN, Route27_Text_MeganIntro, Route27_Text_MeganDefeat
	msgbox Route27_Text_MeganPostBattle, MSGBOX_AUTOCLOSE
	end

Route27_EventScript_TohjoFallsSign::
	msgbox Route27_Text_TohjoFallsSign, MSGBOX_SIGN
	end
