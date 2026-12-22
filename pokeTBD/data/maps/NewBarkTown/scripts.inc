NewBarkTown_MapScripts::
	.byte 0

NewBarkTown_EventScript_Teacher::
	msgbox NewBarkTown_Text_DangerousWithoutMon, MSGBOX_NPC
	end

NewBarkTown_EventScript_Fisher::
	msgbox NewBarkTown_Text_ElmDiscoveredNewMon, MSGBOX_NPC
	end

NewBarkTown_EventScript_TownSign::
	msgbox NewBarkTown_Text_TownSign, MSGBOX_SIGN
	end

NewBarkTown_EventScript_ElmsLabSign::
	msgbox NewBarkTown_Text_ElmsLabSign, MSGBOX_SIGN
	end

@ Silver watches the lab through the window until he steals the last starter.
NewBarkTown_EventScript_Silver::
	lock
	textcolor NPC_TEXT_COLOR_MALE
	msgbox NewBarkTown_Text_SilverSoThisIsTheLab
	closemessage
	faceplayer
	msgbox NewBarkTown_Text_SilverWhatAreYouStaringAt
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceRight
	waitmovement 0
	release
	end

@ Before the player has a starter, the way to Route 29 and its tall grass is closed.
NewBarkTown_EventScript_StopAtWestExit::
	lockall
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox NewBarkTown_Text_NoPokemonTurnBack
	closemessage
	applymovement LOCALID_PLAYER, NewBarkTown_Movement_StepBackEast
	waitmovement 0
	releaseall
	end

NewBarkTown_Movement_StepBackEast::
	walk_right
	step_end

NewBarkTown_EventScript_GoldsHouseSign::
	msgbox NewBarkTown_Text_GoldsHouseSign, MSGBOX_SIGN
	end

NewBarkTown_EventScript_ElmsHouseSign::
	msgbox NewBarkTown_Text_ElmsHouseSign, MSGBOX_SIGN
	end

NewBarkTown_EventScript_NeighborsMailbox::
	msgbox NewBarkTown_Text_NeighborsMailbox, MSGBOX_SIGN
	end
