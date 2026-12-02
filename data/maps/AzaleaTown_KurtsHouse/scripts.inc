AzaleaTown_KurtsHouse_MapScripts::
	.byte 0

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
