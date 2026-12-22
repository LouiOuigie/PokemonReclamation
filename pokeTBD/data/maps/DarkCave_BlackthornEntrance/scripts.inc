DarkCave_BlackthornEntrance_MapScripts::
	.byte 0

@ Crystal's man in BLACKGLASSES: he gives a pair, once, so the player forgets seeing him.
DarkCave_BlackthornEntrance_EventScript_Pharmacist::
	lock
	faceplayer
	goto_if_set FLAG_GOT_BLACKGLASSES, DarkCave_BlackthornEntrance_EventScript_GotBlackglasses
	msgbox DarkCave_BlackthornEntrance_Text_ForgetYouSawMe
	checkitemspace ITEM_BLACK_GLASSES
	goto_if_eq VAR_RESULT, FALSE, DarkCave_BlackthornEntrance_EventScript_BagFull
	giveitem_msg DarkCave_BlackthornEntrance_Text_ReceivedBlackglasses, ITEM_BLACK_GLASSES
	setflag FLAG_GOT_BLACKGLASSES
DarkCave_BlackthornEntrance_EventScript_GotBlackglasses::
	msgbox DarkCave_BlackthornEntrance_Text_BlackglassesExplained
	release
	end

DarkCave_BlackthornEntrance_EventScript_BagFull::
	msgbox Text_BagIsFull
	release
	end
