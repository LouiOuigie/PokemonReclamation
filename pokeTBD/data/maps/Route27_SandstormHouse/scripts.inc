Route27_SandstormHouse_MapScripts::
	.byte 0

@ Crystal's: TM37 SANDSTORM (FireRed's TM37 too) if the first POKeMON's friendship is 150 or more.
Route27_SandstormHouse_EventScript_Woman::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM37_FROM_SANDSTORM_HOUSE, Route27_SandstormHouse_EventScript_Explain
	specialvar VAR_RESULT, GetLeadMonFriendship
	msgbox Route27_SandstormHouse_Text_WhereAreYouOffTo
	goto_if_lt VAR_RESULT, 4, Route27_SandstormHouse_EventScript_Disloyal
	msgbox Route27_SandstormHouse_Text_Loyal
	checkitemspace ITEM_TM37
	goto_if_eq VAR_RESULT, FALSE, Route27_SandstormHouse_EventScript_NoRoom
	giveitem_msg Route27_SandstormHouse_Text_ReceivedTM, ITEM_TM37
	setflag FLAG_GOT_TM37_FROM_SANDSTORM_HOUSE
Route27_SandstormHouse_EventScript_Explain::
	msgbox Route27_SandstormHouse_Text_Sandstorm
	release
	end

Route27_SandstormHouse_EventScript_Disloyal::
	msgbox Route27_SandstormHouse_Text_Disloyal
	release
	end

Route27_SandstormHouse_EventScript_NoRoom::
	msgbox Route27_SandstormHouse_Text_NoRoom
	release
	end
