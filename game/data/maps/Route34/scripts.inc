Route34_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Route34_OnTransition
	.byte 0

@ As in Crystal, the Day-Care Man waits outside while an Egg is ready and is
@ indoors (Route34_DayCare) the rest of the time.
Route34_OnTransition::
	setflag FLAG_HIDE_ROUTE34_DAY_CARE_MAN
	goto_if_unset FLAG_PENDING_DAYCARE_EGG, Route34_EventScript_EndTransition
	clearflag FLAG_HIDE_ROUTE34_DAY_CARE_MAN
Route34_EventScript_EndTransition::
	end

@ Also used by the guards who turn the player back (Route 35, its National Park gate).
Route34_Movement_StepBack::
	walk_down
	step_end

@ ---------------------------------------------------------------------------
@ Day-Care Man (FireRed's Day Care, as on Four Island). The same talk is used
@ indoors (Route34_DayCare). Once the Egg is settled he goes back inside.

Route34_EventScript_DayCareMan::
	goto_if_questlog EventScript_ReleaseEnd
	special QuestLog_CutRecording
	lock
	faceplayer
	call Route34_EventScript_DayCareManTalk
	goto_if_set FLAG_PENDING_DAYCARE_EGG, Route34_EventScript_DayCareManStays
	closemessage
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_eq VAR_0x8004, 16, Route34_EventScript_DayCareManGoesInside
	applymovement LOCALID_ROUTE34_DAY_CARE_MAN, Route34_Movement_DayCareManToDoor
	waitmovement 0
Route34_EventScript_DayCareManGoesInside::
	playse SE_EXIT
	removeobject LOCALID_ROUTE34_DAY_CARE_MAN
	setflag FLAG_HIDE_ROUTE34_DAY_CARE_MAN
Route34_EventScript_DayCareManStays::
	release
	end

Route34_Movement_DayCareManToDoor::
	walk_left
	walk_up
	step_end

Route34_EventScript_DayCareManTalk::
	specialvar VAR_RESULT, GetDueStarterEgg
	goto_if_ne VAR_RESULT, SPECIES_NONE, Route34_EventScript_DayCareStarterEgg
	special GetDaycareMonNicknames
	specialvar VAR_RESULT, GetDaycareState
	goto_if_eq VAR_RESULT, DAYCARE_EGG_WAITING, Route34_EventScript_DayCareEggWaiting
	goto_if_eq VAR_RESULT, DAYCARE_ONE_MON, Route34_EventScript_DayCareCheckOnOneMon
	goto_if_eq VAR_RESULT, DAYCARE_TWO_MONS, Route34_EventScript_DayCareCheckOnTwoMons
	msgbox DayCare_Text_ImDaycareManSpeakToMyWife
	return

@ The starters the player didn't pick (LC notes, 2026-12-13): two Johto Eggs
@ from ELM, then two Kanto Eggs from OAK, one per two JOHTO badges
@ (GetDueStarterEgg in src/daycare.c). Talking again gives the Day Care's own Egg.
Route34_EventScript_DayCareStarterEgg::
	copyvar VAR_0x8004, VAR_RESULT
	call_if_lt VAR_STARTER_EGGS_GIVEN, 2, Route34_EventScript_DayCareElmEggText
	call_if_ge VAR_STARTER_EGGS_GIVEN, 2, Route34_EventScript_DayCareOakEggText
	specialvar VAR_RESULT, CalculatePlayerPartyCount
	goto_if_eq VAR_RESULT, PARTY_SIZE, Route34_EventScript_DayCareStarterEggNoRoom
	giveegg VAR_0x8004
	addvar VAR_STARTER_EGGS_GIVEN, 1
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message DayCare_Text_ReceivedEgg
	call EventScript_RestorePrevTextColor
	playfanfare MUS_LEVEL_UP
	waitfanfare
	waitbuttonpress
	goto_if_eq VAR_STARTER_EGGS_GIVEN, 4, Route34_EventScript_DayCareLastStarterEgg
	msgbox Route34_Text_DayCareMoreEggsLater
	return

Route34_EventScript_DayCareLastStarterEgg::
	msgbox DayCare_Text_TakeGoodCareOfIt
	return

Route34_EventScript_DayCareStarterEggNoRoom::
	msgbox DayCare_Text_YouHaveNoRoomForIt
	return

Route34_EventScript_DayCareElmEggText::
	msgbox Route34_Text_DayCareElmEgg
	return

Route34_EventScript_DayCareOakEggText::
	msgbox Route34_Text_DayCareOakEgg
	return

Route34_EventScript_DayCareEggWaiting::
	msgbox DayCare_Text_DoYouWantEgg, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Route34_EventScript_DayCareAcceptEgg
	msgbox DayCare_Text_IWillKeepDoYouWantIt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Route34_EventScript_DayCareAcceptEgg
	msgbox DayCare_Text_IllKeepIt
	clearflag FLAG_PENDING_DAYCARE_EGG
	special RejectEggFromDayCare
	return

Route34_EventScript_DayCareAcceptEgg::
	specialvar VAR_RESULT, CalculatePlayerPartyCount
	goto_if_ne VAR_RESULT, PARTY_SIZE, Route34_EventScript_DayCareReceivedEgg
	msgbox DayCare_Text_YouHaveNoRoomForIt
	return

Route34_EventScript_DayCareReceivedEgg::
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message DayCare_Text_ReceivedEgg
	call EventScript_RestorePrevTextColor
	playfanfare MUS_LEVEL_UP
	waitfanfare
	waitbuttonpress
	msgbox DayCare_Text_TakeGoodCareOfIt
	special GiveEggFromDaycare
	clearflag FLAG_PENDING_DAYCARE_EGG
	return

Route34_EventScript_DayCareCheckOnOneMon::
	msgbox DayCare_Text_YourMonIsDoingFine
	return

Route34_EventScript_DayCareCheckOnTwoMons::
	msgbox DayCare_Text_YourMonsAreDoingFine
	special SetDaycareCompatibilityString
	special ShowFieldMessageStringVar4
	waitmessage
	waitbuttonpress
	return

@ ---------------------------------------------------------------------------
@ Trainers. Levels are Crystal's +7 (docs/adr/0004). Every trainer here has
@ VS Seeker rematches (sRematches in src/vs_seeker.c): Todd and Gina, Crystal's
@ phone-rematch trainers, get Crystal's later teams; the rest the same team.

Route34_EventScript_Todd::
	trainerbattle_single TRAINER_CAMPER_TODD, Route34_Text_ToddIntro, Route34_Text_ToddDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_ToddRematch
	msgbox Route34_Text_ToddPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_ToddRematch::
	trainerbattle_rematch TRAINER_CAMPER_TODD, Route34_Text_ToddRematchIntro, Route34_Text_ToddDefeat
	msgbox Route34_Text_ToddPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_Gina::
	trainerbattle_single TRAINER_PICNICKER_GINA, Route34_Text_GinaIntro, Route34_Text_GinaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_GinaRematch
	msgbox Route34_Text_GinaPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_GinaRematch::
	trainerbattle_rematch TRAINER_PICNICKER_GINA, Route34_Text_GinaRematchIntro, Route34_Text_GinaDefeat
	msgbox Route34_Text_GinaPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_Samuel::
	trainerbattle_single TRAINER_YOUNGSTER_SAMUEL, Route34_Text_SamuelIntro, Route34_Text_SamuelDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_SamuelRematch
	msgbox Route34_Text_SamuelPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_SamuelRematch::
	trainerbattle_rematch TRAINER_YOUNGSTER_SAMUEL, Route34_Text_SamuelRematchIntro, Route34_Text_SamuelDefeat
	msgbox Route34_Text_SamuelPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_Ian::
	trainerbattle_single TRAINER_YOUNGSTER_IAN, Route34_Text_IanIntro, Route34_Text_IanDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_IanRematch
	msgbox Route34_Text_IanPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_IanRematch::
	trainerbattle_rematch TRAINER_YOUNGSTER_IAN, Route34_Text_IanRematchIntro, Route34_Text_IanDefeat
	msgbox Route34_Text_IanPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_Brandon::
	trainerbattle_single TRAINER_POKEFAN_BRANDON, Route34_Text_BrandonIntro, Route34_Text_BrandonDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_BrandonRematch
	msgbox Route34_Text_BrandonPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_BrandonRematch::
	trainerbattle_rematch TRAINER_POKEFAN_BRANDON, Route34_Text_BrandonRematchIntro, Route34_Text_BrandonDefeat
	msgbox Route34_Text_BrandonPostBattle, MSGBOX_AUTOCLOSE
	end

@ In Crystal Officer Keith only patrols at night. There is no clock yet, so he
@ is always here and battles when spoken to.
Route34_EventScript_Keith::
	trainerbattle_single TRAINER_OFFICER_KEITH, Route34_Text_KeithIntro, Route34_Text_KeithDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_KeithRematch
	msgbox Route34_Text_KeithPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_KeithRematch::
	trainerbattle_rematch TRAINER_OFFICER_KEITH, Route34_Text_KeithRematchIntro, Route34_Text_KeithDefeat
	msgbox Route34_Text_KeithPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_Irene::
	trainerbattle_single TRAINER_COOLTRAINER_IRENE, Route34_Text_IreneIntro, Route34_Text_IreneDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_IreneRematch
	goto_if_defeated TRAINER_COOLTRAINER_KATE, Route34_EventScript_IreneAfterKate
	msgbox Route34_Text_IrenePostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_IreneRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_IRENE, Route34_Text_IreneRematchIntro, Route34_Text_IreneDefeat
	goto_if_defeated TRAINER_COOLTRAINER_KATE, Route34_EventScript_IreneAfterKate
	msgbox Route34_Text_IrenePostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_IreneAfterKate::
	msgbox Route34_Text_IreneAfterKate, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_Jenn::
	trainerbattle_single TRAINER_COOLTRAINER_JENN, Route34_Text_JennIntro, Route34_Text_JennDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_JennRematch
	goto_if_defeated TRAINER_COOLTRAINER_KATE, Route34_EventScript_JennAfterKate
	msgbox Route34_Text_JennPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_JennRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_JENN, Route34_Text_JennRematchIntro, Route34_Text_JennDefeat
	goto_if_defeated TRAINER_COOLTRAINER_KATE, Route34_EventScript_JennAfterKate
	msgbox Route34_Text_JennPostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_JennAfterKate::
	msgbox Route34_Text_JennAfterKate, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_Kate::
	trainerbattle_single TRAINER_COOLTRAINER_KATE, Route34_Text_KateIntro, Route34_Text_KateDefeat, Route34_EventScript_KateGiveSoftSand
	goto_if_unset FLAG_GOT_SOFT_SAND_FROM_KATE, Route34_EventScript_KateGiveSoftSand
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route34_EventScript_KateRematch
	msgbox Route34_Text_KatePostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_KateRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_KATE, Route34_Text_KateRematchIntro, Route34_Text_KateDefeat
	msgbox Route34_Text_KatePostBattle, MSGBOX_AUTOCLOSE
	end

Route34_EventScript_KateGiveSoftSand::
	lock
	faceplayer
	goto_if_set FLAG_GOT_SOFT_SAND_FROM_KATE, Route34_EventScript_KateAgain    @ beaten again after the summit
	msgbox Route34_Text_KateOfferSoftSand
	checkitemspace ITEM_SOFT_SAND
	goto_if_eq VAR_RESULT, FALSE, Route34_EventScript_KateNoRoom
	giveitem_msg Route34_Text_ReceivedSoftSand, ITEM_SOFT_SAND
	setflag FLAG_GOT_SOFT_SAND_FROM_KATE
	msgbox Route34_Text_KatePostBattle
	release
	end

Route34_EventScript_KateAgain::
	msgbox Route34_Text_KatePostBattle
	release
	end

Route34_EventScript_KateNoRoom::
	msgbox Route34_Text_KateNoRoom
	release
	end

@ ---------------------------------------------------------------------------

Route34_EventScript_RouteSign::
	msgbox Route34_Text_RouteSign, MSGBOX_SIGN
	end

Route34_EventScript_DayCareSign::
	msgbox Route34_Text_DayCareSign, MSGBOX_SIGN
	end

Route34_EventScript_TrainerTips::
	msgbox Route34_Text_TrainerTips, MSGBOX_SIGN
	end
