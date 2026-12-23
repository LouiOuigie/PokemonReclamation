Route35_GoldenrodGate_MapScripts::
	.byte 0

@ Randy's errand, as in Crystal: he gives Kenya (src/kenya.c) to take to his friend, the sleepy
@ man on Route 31, and gives an HP UP once Kenya is delivered.
Route35_GoldenrodGate_EventScript_Randy::
	lock
	faceplayer
	goto_if_set FLAG_GOT_HP_UP_FROM_RANDY, Route35_GoldenrodGate_EventScript_RandyDone
	goto_if_set FLAG_GAVE_KENYA, Route35_GoldenrodGate_EventScript_RandyReward
	goto_if_set FLAG_GOT_KENYA, Route35_GoldenrodGate_EventScript_RandyReminder
	msgbox Route35_GoldenrodGate_Text_RandyAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route35_GoldenrodGate_EventScript_RandyRefused
	msgbox Route35_GoldenrodGate_Text_RandyThanks
	getpartysize
	goto_if_eq VAR_RESULT, PARTY_SIZE, Route35_GoldenrodGate_EventScript_RandyPartyFull
	special GiveKenya
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message Route35_GoldenrodGate_Text_ReceivedKenya
	waitmessage
	waitfanfare
	call EventScript_RestorePrevTextColor
	setflag FLAG_GOT_KENYA
Route35_GoldenrodGate_EventScript_RandyReminder::
	msgbox Route35_GoldenrodGate_Text_RandyReminder
	release
	end

Route35_GoldenrodGate_EventScript_RandyPartyFull::
	msgbox Route35_GoldenrodGate_Text_RandyPartyFull
	release
	end

Route35_GoldenrodGate_EventScript_RandyRefused::
	msgbox Route35_GoldenrodGate_Text_RandyRefused
	release
	end

Route35_GoldenrodGate_EventScript_RandyReward::
	msgbox Route35_GoldenrodGate_Text_RandyReward
	checkitemspace ITEM_HP_UP
	goto_if_eq VAR_RESULT, FALSE, Route35_GoldenrodGate_EventScript_RandyNoRoom
	giveitem_msg Route35_GoldenrodGate_Text_ReceivedHPUp, ITEM_HP_UP
	setflag FLAG_GOT_HP_UP_FROM_RANDY
Route35_GoldenrodGate_EventScript_RandyDone::
	msgbox Route35_GoldenrodGate_Text_RandyDone
	release
	end

Route35_GoldenrodGate_EventScript_RandyNoRoom::
	msgbox Route35_GoldenrodGate_Text_RandyNoRoom
	release
	end

Route35_GoldenrodGate_EventScript_PokefanF::
	goto_if_set FLAG_FOUGHT_SUDOWOODO, Route35_GoldenrodGate_EventScript_PokefanFAfter
	msgbox Route35_GoldenrodGate_Text_PokefanF, MSGBOX_NPC
	end

Route35_GoldenrodGate_EventScript_PokefanFAfter::
	msgbox Route35_GoldenrodGate_Text_PokefanFAfter, MSGBOX_NPC
	end

Route35_GoldenrodGate_EventScript_Fisher::
	msgbox Route35_GoldenrodGate_Text_Fisher, MSGBOX_NPC
	end
