Route28_House_MapScripts::
	.byte 0

@ Crystal's celebrity gives STEEL WING for keeping her secret. This game gives that TM elsewhere, and
@ TM15 nowhere else.
Route28_House_EventScript_Celebrity::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM15_FROM_CELEBRITY, Route28_House_EventScript_CelebrityAfter
	msgbox Route28_House_Text_Celebrity
	checkitemspace ITEM_TM15
	goto_if_eq VAR_RESULT, FALSE, Route28_House_EventScript_CelebrityNoRoom
	giveitem_msg Route28_House_Text_ReceivedTM15, ITEM_TM15
	setflag FLAG_GOT_TM15_FROM_CELEBRITY
Route28_House_EventScript_CelebrityAfter::
	msgbox Route28_House_Text_CelebrityAfter
	release
	end

Route28_House_EventScript_CelebrityNoRoom::
	msgbox Route28_House_Text_CelebrityNoRoom
	release
	end

Route28_House_EventScript_Fearow::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_FEAROW, CRY_MODE_NORMAL
	msgbox Route28_House_Text_Fearow
	waitmoncry
	release
	end
