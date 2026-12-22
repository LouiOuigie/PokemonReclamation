@ The Bug-Catching Contest (src/bug_contest.c, include/constants/bug_contest.h), after Crystal's
@ maps/Route35NationalParkGate.asm, Route36NationalParkGate.asm and engine/events/std_scripts.asm.
@ The gates' officers register the player; the park (NationalPark_BugContest) is where they
@ catch; the results are read out in the Route 36 gate.

@ ---------------------------------------------------------------------------
@ Registration. Call with the officer facing the player. VAR_0x8005 = TRUE if the contest started
@ (the caller then walks the player out and warps into NationalPark_BugContest).
BugContest_EventScript_Register::
	setvar VAR_0x8005, FALSE
	msgbox BugContest_Text_AskToJoin, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BugContest_EventScript_Declined
	special BugContest_GetPartyCount
	copyvar VAR_0x8006, VAR_RESULT
	goto_if_eq VAR_0x8006, 1, BugContest_EventScript_Enter
	bufferpartymonnick STR_VAR_1, 0
	msgbox BugContest_Text_UseFirstMon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BugContest_EventScript_ChooseMon
BugContest_EventScript_Enter::
	special BugContest_Enter
	goto_if_eq VAR_RESULT, BUG_CONTEST_ENTER_FAINTED, BugContest_EventScript_FirstMonFainted
	goto_if_eq VAR_RESULT, BUG_CONTEST_ENTER_EGG, BugContest_EventScript_FirstMonEgg
	goto_if_eq VAR_0x8006, 1, BugContest_EventScript_GiveBalls
	msgbox BugContest_Text_WellHoldYourMon
	playfanfare MUS_OBTAIN_ITEM
	message BugContest_Text_MonLeftWithHelper
	waitmessage
	waitfanfare
BugContest_EventScript_GiveBalls::
	msgbox BugContest_Text_HereAreParkBalls
	playfanfare MUS_OBTAIN_ITEM
	message BugContest_Text_ReceivedParkBalls
	waitmessage
	waitfanfare
	msgbox BugContest_Text_Rules
	closemessage
	setvar VAR_0x8005, TRUE
	return

BugContest_EventScript_Declined::
	msgbox BugContest_Text_TakePartInFuture
	return

BugContest_EventScript_ChooseMon::
	msgbox BugContest_Text_ChooseMonAndComeBack
	return

BugContest_EventScript_FirstMonFainted::
	msgbox BugContest_Text_FirstMonCantBattle
	return

BugContest_EventScript_FirstMonEgg::
	msgbox BugContest_Text_EggAsFirstMon
	return

@ ---------------------------------------------------------------------------
@ In the park.

@ After every contest battle (src/battle_setup.c): keep or switch the catch; the last ball ends it.
BugContest_EventScript_AfterBattle::
	lockall
	special BugContest_TakeCatch
	goto_if_eq VAR_RESULT, BUG_CONTEST_NO_CATCH, BugContest_EventScript_CheckBalls
	goto_if_eq VAR_RESULT, BUG_CONTEST_FIRST_CATCH, BugContest_EventScript_Kept
	msgbox BugContest_Text_AlreadyCaught, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BugContest_EventScript_CheckBalls
	special BugContest_SwitchCatch
BugContest_EventScript_Kept::
	msgbox BugContest_Text_CaughtMon
BugContest_EventScript_CheckBalls::
	special BugContest_GetBallsLeft
	goto_if_eq VAR_RESULT, 0, BugContest_EventScript_OutOfBalls
	releaseall
	end

BugContest_EventScript_OutOfBalls::
	playse SE_DING_DONG
	msgbox BugContest_Text_ContestIsOver
	goto BugContest_EventScript_GoToResults

BugContest_EventScript_TimesUp::
	lockall
	playse SE_DING_DONG
	msgbox BugContest_Text_TimesUp
	goto BugContest_EventScript_GoToResults

@ The player's POKéMON fainted in battle: healed, and the contest is over (Crystal's whiteout).
BugContest_EventScript_Lost::
	lockall
	msgbox BugContest_Text_ContestIsOver
	goto BugContest_EventScript_GoToResults

@ ...or from poison, walking (data/scripts/white_out.inc).
BugContest_EventScript_LostInField::
	special HealPlayerParty
	msgbox BugContest_Text_ContestIsOver
	goto BugContest_EventScript_GoToResults

@ START > RETIRE.
BugContest_EventScript_QuitPrompt::
	lockall
	msgbox BugContest_Text_WantToQuit, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, BugContest_EventScript_GoToResults
	releaseall
	end

BugContest_EventScript_GoToResults::
	closemessage
	setvar VAR_BUG_CONTEST, BUG_CONTEST_JUDGING
	warp MAP_ROUTE36_NATIONAL_PARK_GATE, 8, 4
	waitstate
	end

@ Leaving through a gate while the contest runs: the gate's ON_FRAME script calls this.
@ VAR_RESULT = YES to finish now.
BugContest_EventScript_AskToFinish::
	special BugContest_BufferMinutesLeft
	msgbox BugContest_Text_WantToFinish, MSGBOX_YESNO
	return

@ ---------------------------------------------------------------------------
@ The results, in the Route 36 gate (its ON_FRAME script, VAR_BUG_CONTEST = BUG_CONTEST_JUDGING).
BugContest_EventScript_Results::
	lockall
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox BugContest_Text_ReadyToJudge
	special BugContest_Judge
	copyvar VAR_0x8009, VAR_RESULT
	setvar VAR_0x8004, 3
	special BugContest_BufferPlace
	msgbox BugContest_Text_ThirdPlace
	setvar VAR_0x8004, 2
	special BugContest_BufferPlace
	msgbox BugContest_Text_SecondPlace
	setvar VAR_0x8004, 1
	special BugContest_BufferPlace
	playfanfare MUS_LEVEL_UP
	message BugContest_Text_FirstPlace
	waitmessage
	waitfanfare
	waitbuttonpress
	switch VAR_0x8009
	case 1, BugContest_EventScript_FirstPlace
	case 2, BugContest_EventScript_SecondPlace
	case 3, BugContest_EventScript_ThirdPlace
	msgbox BugContest_Text_ConsolationPrize
	bufferitemname STR_VAR_2, ITEM_ORAN_BERRY
	giveitem_msg BugContest_Text_ReceivedPrize, ITEM_ORAN_BERRY
	msgbox BugContest_Text_DidNotWin
	goto BugContest_EventScript_FinishUp

BugContest_EventScript_FirstPlace::
	setflag FLAG_TEMP_B                        @ the contestants congratulate the winner
	buffernumberstring STR_VAR_1, VAR_0x8009
	bufferitemname STR_VAR_2, ITEM_SUN_STONE
	msgbox BugContest_Text_PlayerWonAPrize
	giveitem_msg BugContest_Text_ReceivedPrize, ITEM_SUN_STONE
	goto BugContest_EventScript_JoinUsNextTime

BugContest_EventScript_SecondPlace::
	buffernumberstring STR_VAR_1, VAR_0x8009
	bufferitemname STR_VAR_2, ITEM_EVERSTONE
	msgbox BugContest_Text_PlayerWonAPrize
	giveitem_msg BugContest_Text_ReceivedPrize, ITEM_EVERSTONE
	goto BugContest_EventScript_JoinUsNextTime

BugContest_EventScript_ThirdPlace::
	buffernumberstring STR_VAR_1, VAR_0x8009
	bufferitemname STR_VAR_2, ITEM_SITRUS_BERRY      @ Crystal's GOLD BERRY
	msgbox BugContest_Text_PlayerWonAPrize
	giveitem_msg BugContest_Text_ReceivedPrize, ITEM_SITRUS_BERRY
BugContest_EventScript_JoinUsNextTime::
	msgbox BugContest_Text_JoinUsNextTime
BugContest_EventScript_FinishUp::
	special BugContest_ReturnMons
	copyvar VAR_0x8009, VAR_RESULT
	goto_if_eq VAR_0x8005, 0, BugContest_EventScript_GiveCatch
	msgbox BugContest_Text_ReturnParty
BugContest_EventScript_GiveCatch::
	goto_if_eq VAR_0x8009, BUG_CONTEST_CATCH_NONE, BugContest_EventScript_Done
	goto_if_eq VAR_0x8009, BUG_CONTEST_CATCH_PC, BugContest_EventScript_CatchToPC
	playfanfare MUS_OBTAIN_ITEM
	message BugContest_Text_KeptCatch
	waitmessage
	waitfanfare
	waitbuttonpress
	goto BugContest_EventScript_Done

BugContest_EventScript_CatchToPC::
	msgbox BugContest_Text_PartyFull
BugContest_EventScript_Done::
	closemessage
	releaseall
	end

@ ---------------------------------------------------------------------------
BugContest_Text_AskToJoin::
	.string "The Bug-Catching Contest is on!\p"
	.string "The rules are simple.\p"
	.string "Using one of your POKéMON, catch\n"
	.string "a bug POKéMON to be judged.\p"
	.string "Would you like to give it a try?$"

BugContest_Text_UseFirstMon::
	.string "Uh-oh…\n"
	.string "You have more than one POKéMON.\p"
	.string "You'll have to use {STR_VAR_1},\n"
	.string "the first POKéMON in your party.\p"
	.string "Is that OK with you?$"

BugContest_Text_WellHoldYourMon::
	.string "Fine, we'll hold your other\n"
	.string "POKéMON while you compete.$"

BugContest_Text_MonLeftWithHelper::
	.string "{PLAYER}'s POKéMON were left with\n"
	.string "the CONTEST HELPER.$"

BugContest_Text_HereAreParkBalls::
	.string "Here are the PARK BALLS for the\n"
	.string "Contest.$"

BugContest_Text_ReceivedParkBalls::
	.string "{PLAYER} received 20 PARK BALLS.$"

BugContest_Text_Rules::
	.string "The person who gets the strongest\n"
	.string "bug POKéMON is the winner.\p"
	.string "You have 20 minutes.\p"
	.string "If you run out of PARK BALLS,\n"
	.string "you're done.\p"
	.string "You can keep the last POKéMON you\n"
	.string "catch as your own.\p"
	.string "Go out and catch the strongest bug\n"
	.string "POKéMON you can find!$"

BugContest_Text_TakePartInFuture::
	.string "OK. We hope you'll take part in\n"
	.string "the future.$"

BugContest_Text_ChooseMonAndComeBack::
	.string "Please choose the POKéMON to be\n"
	.string "used in the Contest, then come\l"
	.string "see me.$"

BugContest_Text_FirstMonCantBattle::
	.string "Uh-oh…\n"
	.string "The first POKéMON in your party\l"
	.string "can't battle.\p"
	.string "Please switch it with the POKéMON\n"
	.string "you want to use, then come see me.$"

BugContest_Text_EggAsFirstMon::
	.string "Uh-oh…\n"
	.string "You have an EGG as the first\l"
	.string "POKéMON in your party.\p"
	.string "Please switch it with the POKéMON\n"
	.string "you want to use, then come see me.$"

BugContest_Text_CaughtMon::
	.string "Caught {STR_VAR_1}!$"

BugContest_Text_AlreadyCaught::
	.string "You already caught a {STR_VAR_2}\n"
	.string "(Lv. {STR_VAR_3}).\p"
	.string "Switch it for {STR_VAR_1}?$"

BugContest_Text_TimesUp::
	.string "ANNOUNCER: BEEEP!\p"
	.string "Time's up!$"

BugContest_Text_ContestIsOver::
	.string "ANNOUNCER: The Contest is over!$"

BugContest_Text_WantToQuit::
	.string "Do you want to end the Contest?$"

BugContest_Text_WantToFinish::
	.string "You still have {STR_VAR_1} minute(s)\n"
	.string "left.\p"
	.string "Do you want to finish now?$"

BugContest_Text_GoFinish::
	.string "OK. Please get back outside and\n"
	.string "finish up.$"

BugContest_Text_ReadyToJudge::
	.string "We will now judge the POKéMON\n"
	.string "you've caught.\p"
	.string "…… ……\n"
	.string "…… ……\p"
	.string "We have chosen the winners!\p"
	.string "Are you ready for this?$"

BugContest_Text_ThirdPlace::
	.string "Placing third was\n"
	.string "{STR_VAR_1},\p"
	.string "who caught a {STR_VAR_2}!\p"
	.string "The score was {STR_VAR_3} points!$"

BugContest_Text_SecondPlace::
	.string "Placing second was\n"
	.string "{STR_VAR_1},\p"
	.string "who caught a {STR_VAR_2}!\p"
	.string "The score was {STR_VAR_3} points!$"

BugContest_Text_FirstPlace::
	.string "This Bug-Catching Contest winner\n"
	.string "is…\p"
	.string "{STR_VAR_1},\n"
	.string "who caught a {STR_VAR_2}!\p"
	.string "The winning score was\n"
	.string "{STR_VAR_3} points!$"

BugContest_Text_PlayerWonAPrize::
	.string "{PLAYER}, the No.{STR_VAR_1}\n"
	.string "finisher, wins {STR_VAR_2}!$"

BugContest_Text_ReceivedPrize::
	.string "{PLAYER} received {STR_VAR_2}.$"

BugContest_Text_ConsolationPrize::
	.string "Everyone else gets an ORAN BERRY\n"
	.string "as a consolation prize!$"

BugContest_Text_DidNotWin::
	.string "We hope you do better next time.$"

BugContest_Text_JoinUsNextTime::
	.string "Please join us for the next\n"
	.string "Contest!$"

BugContest_Text_ReturnParty::
	.string "We'll return the POKéMON we kept\n"
	.string "for you. Here you go!$"

BugContest_Text_KeptCatch::
	.string "{PLAYER} kept the {STR_VAR_1}!$"

BugContest_Text_PartyFull::
	.string "Your party's full, so the {STR_VAR_1}\n"
	.string "was sent to your BOX in the PC.$"
