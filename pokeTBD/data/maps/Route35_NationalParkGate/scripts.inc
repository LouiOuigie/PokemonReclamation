Route35_NationalParkGate_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Route35_NationalParkGate_OnFrame
	.byte 0

Route35_NationalParkGate_OnFrame::
	map_script_2 VAR_BUG_CONTEST, BUG_CONTEST_RUNNING, Route35_NationalParkGate_EventScript_LeaveContestEarly
	.2byte 0

@ The Bug-Catching Contest officer (data/scripts/bug_contest.inc).
Route35_NationalParkGate_EventScript_Officer::
	lock
	faceplayer
	call BugContest_EventScript_Register
	goto_if_eq VAR_0x8005, FALSE, Route35_NationalParkGate_EventScript_Release
	playse SE_EXIT
	warp MAP_NATIONAL_PARK_BUG_CONTEST, 10, 46
	waitstate
	end

Route35_NationalParkGate_EventScript_Release::
	release
	end

Route35_NationalParkGate_EventScript_LeaveContestEarly::
	lockall
	call BugContest_EventScript_AskToFinish
	goto_if_eq VAR_RESULT, YES, Route35_NationalParkGate_EventScript_FinishNow
	msgbox BugContest_Text_GoFinish
	closemessage
	warp MAP_NATIONAL_PARK_BUG_CONTEST, 10, 46
	waitstate
	end

Route35_NationalParkGate_EventScript_FinishNow::
	msgbox Route35_NationalParkGate_Text_WaitAtNorthGate
	goto BugContest_EventScript_GoToResults

Route35_NationalParkGate_EventScript_Youngster::
	msgbox Route35_NationalParkGate_Text_Youngster, MSGBOX_NPC
	end
