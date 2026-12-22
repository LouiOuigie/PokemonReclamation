AzaleaTown_KurtsHouse_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, AzaleaTown_KurtsHouse_OnTransition
	.byte 0

@ While the forest is restless (VAR_CELEBI_SCENE 5) KURT is outside.
AzaleaTown_KurtsHouse_OnTransition::
	goto_if_eq VAR_CELEBI_SCENE, 5, AzaleaTown_KurtsHouse_EventScript_HideKurt
	goto_if_eq VAR_CELEBI_SCENE, 6, AzaleaTown_KurtsHouse_EventScript_ShowKurt
	end

AzaleaTown_KurtsHouse_EventScript_HideKurt::
	setflag FLAG_HIDE_KURTS_HOUSE_KURT
	end

AzaleaTown_KurtsHouse_EventScript_ShowKurt::
	clearflag FLAG_HIDE_KURTS_HOUSE_KURT
	end

AzaleaTown_KurtsHouse_EventScript_Bookshelf::
	msgbox AzaleaTown_KurtsHouse_Text_Bookshelf, MSGBOX_SIGN
	end

AzaleaTown_KurtsHouse_EventScript_OakPhoto::
	msgbox AzaleaTown_KurtsHouse_Text_OakPhoto, MSGBOX_SIGN
	end

AzaleaTown_KurtsHouse_EventScript_Radio::
	msgbox AzaleaTown_KurtsHouse_Text_Radio, MSGBOX_SIGN
	end

@ ---- Story ----
AzaleaTown_KurtsHouse_EventScript_Kurt::
	lock
	faceplayer
	goto_if_ge VAR_MAP_SCENE_AZALEA_TOWN, 3, AzaleaTown_KurtsHouse_EventScript_KurtAfterWell
	msgbox AzaleaTown_KurtsHouse_Text_KurtRocketsAtWell
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_KURTS_HOUSE_KURT
	setflag FLAG_HIDE_KURTS_HOUSE_KURT
	setflag FLAG_HIDE_AZALEA_TOWN_WELL_GUARD
	clearflag FLAG_HIDE_SLOWPOKE_WELL_KURT
	clearflag FLAG_HIDE_SLOWPOKE_WELL_GOLD
	setvar VAR_MAP_SCENE_AZALEA_TOWN, 1
	playse SE_EXIT
	waitse
	fadescreen FADE_FROM_BLACK
	release
	end

@ KURT's apricorn balls do not exist under FireRed's rules, so his thanks is
@ a Net Ball, the nearest thing to his Lure Ball.
AzaleaTown_KurtsHouse_EventScript_KurtAfterWell::
	goto_if_set FLAG_GOT_BALL_FROM_KURT, AzaleaTown_KurtsHouse_EventScript_KurtChat
	msgbox AzaleaTown_KurtsHouse_Text_KurtThanks
	checkitemspace ITEM_NET_BALL
	goto_if_eq VAR_RESULT, FALSE, AzaleaTown_KurtsHouse_EventScript_KurtNoRoom
	giveitem_msg AzaleaTown_KurtsHouse_Text_ReceivedNetBall, ITEM_NET_BALL
	setflag FLAG_GOT_BALL_FROM_KURT
AzaleaTown_KurtsHouse_EventScript_KurtChat::
	call_if_set FLAG_BEAT_MAX_IN_SLOWPOKE_WELL, AzaleaTown_KurtsHouse_EventScript_KurtSawTheWin
	goto_if_eq VAR_CELEBI_SCENE, 1, AzaleaTown_KurtsHouse_EventScript_KurtTakesGSBall
	goto_if_eq VAR_CELEBI_SCENE, 2, AzaleaTown_KurtsHouse_EventScript_KurtChecking
	goto_if_eq VAR_CELEBI_SCENE, 3, AzaleaTown_KurtsHouse_EventScript_KurtRunsOut
	goto_if_set FLAG_CAUGHT_CELEBI, AzaleaTown_KurtsHouse_EventScript_KurtInspired
	goto_if_eq VAR_CELEBI_SCENE, 6, AzaleaTown_KurtsHouse_EventScript_KurtAboutShrine
	msgbox AzaleaTown_KurtsHouse_Text_KurtChat
	release
	end

AzaleaTown_KurtsHouse_EventScript_KurtNoRoom::
	msgbox AzaleaTown_KurtsHouse_Text_KurtNoRoom
	release
	end

AzaleaTown_KurtsHouse_EventScript_Granddaughter::
	lock
	faceplayer
	goto_if_eq VAR_CELEBI_SCENE, 2, AzaleaTown_KurtsHouse_EventScript_GranddaughterGSBall
	goto_if_eq VAR_CELEBI_SCENE, 4, AzaleaTown_KurtsHouse_EventScript_GranddaughterGrandpaOut
	goto_if_eq VAR_CELEBI_SCENE, 5, AzaleaTown_KurtsHouse_EventScript_GranddaughterGrandpaOut
	goto_if_ge VAR_MAP_SCENE_AZALEA_TOWN, 3, AzaleaTown_KurtsHouse_EventScript_GranddaughterHappy
	goto_if_ge VAR_MAP_SCENE_AZALEA_TOWN, 1, AzaleaTown_KurtsHouse_EventScript_GranddaughterWorried
	msgbox AzaleaTown_KurtsHouse_Text_GranddaughterSlowpokeGone
	release
	end

AzaleaTown_KurtsHouse_EventScript_GranddaughterWorried::
	msgbox AzaleaTown_KurtsHouse_Text_GranddaughterGrandpaGone
	release
	end

AzaleaTown_KurtsHouse_EventScript_GranddaughterHappy::
	msgbox AzaleaTown_KurtsHouse_Text_GranddaughterHappy
	release
	end

AzaleaTown_KurtsHouse_EventScript_Slowpoke::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_SLOWPOKE, CRY_MODE_NORMAL
	msgbox AzaleaTown_KurtsHouse_Text_Slowpoke
	waitmoncry
	release
	end

AzaleaTown_KurtsHouse_EventScript_GranddaughterGSBall::
	msgbox AzaleaTown_KurtsHouse_Text_GranddaughterGSBall
	release
	end

AzaleaTown_KurtsHouse_EventScript_GranddaughterGrandpaOut::
	msgbox AzaleaTown_KurtsHouse_Text_GranddaughterGrandpaOut
	release
	end

@ ---- The GS BALL (Crystal's scenes) ----
@ Crystal's KURT needs a day. Without a clock he needs the player to leave Azalea Town:
@ TryFinishKurtsCheck (src/celebi.c) then sets VAR_CELEBI_SCENE 3.
AzaleaTown_KurtsHouse_EventScript_KurtTakesGSBall::
	msgbox AzaleaTown_KurtsHouse_Text_KurtWhatIsThat
	removeitem ITEM_GS_BALL
	setvar VAR_CELEBI_SCENE, 2
	release
	end

AzaleaTown_KurtsHouse_EventScript_KurtChecking::
	msgbox AzaleaTown_KurtsHouse_Text_KurtChecking
	release
	end

AzaleaTown_KurtsHouse_EventScript_KurtRunsOut::
	msgbox AzaleaTown_KurtsHouse_Text_KurtBallShook
	closemessage
	fadeoutbgm 4
	playse SE_PIN
	applymovement LOCALID_KURTS_HOUSE_KURT, Common_Movement_ExclamationMark
	waitmovement 0
	delay 30
	specialvar VAR_RESULT, GetPlayerFacingDirection
	call_if_eq VAR_RESULT, DIR_NORTH, AzaleaTown_KurtsHouse_EventScript_KurtRunsAroundPlayer
	call_if_ne VAR_RESULT, DIR_NORTH, AzaleaTown_KurtsHouse_EventScript_KurtRunsStraight
	playse SE_EXIT
	removeobject LOCALID_KURTS_HOUSE_KURT
	setvar VAR_CELEBI_SCENE, 4
	waitse
	delay 30
	fadeinbgm 4
	release
	end

AzaleaTown_KurtsHouse_EventScript_KurtRunsAroundPlayer::
	applymovement LOCALID_PLAYER, AzaleaTown_KurtsHouse_Movement_PlayerWatchesKurtLeave
	applymovement LOCALID_KURTS_HOUSE_KURT, AzaleaTown_KurtsHouse_Movement_KurtRunsAroundPlayer
	waitmovement 0
	return

AzaleaTown_KurtsHouse_EventScript_KurtRunsStraight::
	applymovement LOCALID_PLAYER, AzaleaTown_KurtsHouse_Movement_PlayerWatchesKurtLeave
	applymovement LOCALID_KURTS_HOUSE_KURT, AzaleaTown_KurtsHouse_Movement_KurtRunsStraight
	waitmovement 0
	return

AzaleaTown_KurtsHouse_EventScript_KurtInspired::
	msgbox AzaleaTown_KurtsHouse_Text_KurtInspired
	release
	end

AzaleaTown_KurtsHouse_EventScript_KurtAboutShrine::
	msgbox AzaleaTown_KurtsHouse_Text_KurtAboutShrine
	release
	end

@ From (3,3) to the door mat (4,8)
AzaleaTown_KurtsHouse_Movement_KurtRunsAroundPlayer::
	walk_fast_right
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

AzaleaTown_KurtsHouse_Movement_KurtRunsStraight::
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_right
	walk_fast_down
	step_end

AzaleaTown_KurtsHouse_Movement_PlayerWatchesKurtLeave::
	delay_16
	delay_16
	walk_in_place_faster_down
	step_end

@ Issue 48: for a player who beat MAX in the SLOWPOKE WELL, where they are meant to lose. Once.
AzaleaTown_KurtsHouse_EventScript_KurtSawTheWin::
	goto_if_set FLAG_GOT_LUXURY_BALLS_FROM_KURT, EventScript_Return
	checkitemspace ITEM_LUXURY_BALL, 5
	goto_if_eq VAR_RESULT, FALSE, EventScript_Return
	msgbox AzaleaTown_KurtsHouse_Text_KurtSawTheWin
	giveitem ITEM_LUXURY_BALL, 5
	setflag FLAG_GOT_LUXURY_BALLS_FROM_KURT
	return
