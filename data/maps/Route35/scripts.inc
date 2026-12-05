Route35_MapScripts::
	.byte 0
@ ---------------------------------------------------------------------------
@ Trainers. Levels are Crystal's +8, around Whitney (docs/adr/0004). Every trainer here has
@ VS Seeker rematches (sRematches in src/vs_seeker.c): Arnie, Crystal's phone-rematch
@ trainer, gets Crystal's later teams; the rest the same team. Officer Dirk battles at
@ any time (no day and night yet).

Route35_EventScript_Ivan::
	trainerbattle_single TRAINER_CAMPER_IVAN, Route35_Text_IvanIntro, Route35_Text_IvanDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_IvanRematch
	msgbox Route35_Text_IvanPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_IvanRematch::
	trainerbattle_rematch TRAINER_CAMPER_IVAN, Route35_Text_IvanRematchIntro, Route35_Text_IvanDefeat
	msgbox Route35_Text_IvanPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Elliot::
	trainerbattle_single TRAINER_CAMPER_ELLIOT, Route35_Text_ElliotIntro, Route35_Text_ElliotDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_ElliotRematch
	msgbox Route35_Text_ElliotPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_ElliotRematch::
	trainerbattle_rematch TRAINER_CAMPER_ELLIOT, Route35_Text_ElliotRematchIntro, Route35_Text_ElliotDefeat
	msgbox Route35_Text_ElliotPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Brooke::
	trainerbattle_single TRAINER_PICNICKER_BROOKE, Route35_Text_BrookeIntro, Route35_Text_BrookeDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_BrookeRematch
	msgbox Route35_Text_BrookePostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_BrookeRematch::
	trainerbattle_rematch TRAINER_PICNICKER_BROOKE, Route35_Text_BrookeRematchIntro, Route35_Text_BrookeDefeat
	msgbox Route35_Text_BrookePostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Kim::
	trainerbattle_single TRAINER_PICNICKER_KIM, Route35_Text_KimIntro, Route35_Text_KimDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_KimRematch
	msgbox Route35_Text_KimPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_KimRematch::
	trainerbattle_rematch TRAINER_PICNICKER_KIM, Route35_Text_KimRematchIntro, Route35_Text_KimDefeat
	msgbox Route35_Text_KimPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Bryan::
	trainerbattle_single TRAINER_BIRD_KEEPER_BRYAN, Route35_Text_BryanIntro, Route35_Text_BryanDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_BryanRematch
	msgbox Route35_Text_BryanPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_BryanRematch::
	trainerbattle_rematch TRAINER_BIRD_KEEPER_BRYAN, Route35_Text_BryanRematchIntro, Route35_Text_BryanDefeat
	msgbox Route35_Text_BryanPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Walt::
	trainerbattle_single TRAINER_FIREBREATHER_WALT, Route35_Text_WaltIntro, Route35_Text_WaltDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_WaltRematch
	msgbox Route35_Text_WaltPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_WaltRematch::
	trainerbattle_rematch TRAINER_FIREBREATHER_WALT, Route35_Text_WaltRematchIntro, Route35_Text_WaltDefeat
	msgbox Route35_Text_WaltPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Arnie::
	trainerbattle_single TRAINER_BUG_CATCHER_ARNIE, Route35_Text_ArnieIntro, Route35_Text_ArnieDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_ArnieRematch
	msgbox Route35_Text_ArniePostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_ArnieRematch::
	trainerbattle_rematch TRAINER_BUG_CATCHER_ARNIE, Route35_Text_ArnieRematchIntro, Route35_Text_ArnieDefeat
	msgbox Route35_Text_ArniePostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Irwin::
	trainerbattle_single TRAINER_JUGGLER_IRWIN, Route35_Text_IrwinIntro, Route35_Text_IrwinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_IrwinRematch
	msgbox Route35_Text_IrwinPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_IrwinRematch::
	trainerbattle_rematch TRAINER_JUGGLER_IRWIN, Route35_Text_IrwinRematchIntro, Route35_Text_IrwinDefeat
	msgbox Route35_Text_IrwinPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_Dirk::
	trainerbattle_single TRAINER_OFFICER_DIRK, Route35_Text_DirkIntro, Route35_Text_DirkDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route35_EventScript_DirkRematch
	msgbox Route35_Text_DirkPostBattle, MSGBOX_AUTOCLOSE
	end

Route35_EventScript_DirkRematch::
	trainerbattle_rematch TRAINER_OFFICER_DIRK, Route35_Text_DirkRematchIntro, Route35_Text_DirkDefeat
	msgbox Route35_Text_DirkPostBattle, MSGBOX_AUTOCLOSE
	end

@ ---------------------------------------------------------------------------

Route35_EventScript_RouteSign::
	msgbox Route35_Text_RouteSign, MSGBOX_SIGN
	end

@ Route 36 is not built yet; remove the guard, his trigger and add the north connection when it is.
Route35_EventScript_Route36Guard::
	msgbox Route35_Text_Route36Closed, MSGBOX_NPC
	end

Route35_EventScript_Route36GuardStop::
	lockall
	applymovement LOCALID_ROUTE35_ROUTE36_GUARD, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	msgbox Route35_Text_Route36Closed
	closemessage
	applymovement LOCALID_ROUTE35_ROUTE36_GUARD, Common_Movement_WalkInPlaceFasterDown
	applymovement OBJ_EVENT_ID_PLAYER, Route34_Movement_StepBack
	waitmovement 0
	releaseall
	end
