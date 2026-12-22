Route39_Barn_MapScripts::
	.byte 0

Route39_Barn_EventScript_Twin1::
	lock
	faceplayer
	goto_if_set FLAG_HEALED_MOOMOO, Route39_Barn_EventScript_Twin1Healed
	msgbox Route39_Barn_Text_TwinSick
	goto Route39_Barn_EventScript_Twin1Turn
Route39_Barn_EventScript_Twin1Healed::
	msgbox Route39_Barn_Text_TwinFeeding
Route39_Barn_EventScript_Twin1Turn::
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

Route39_Barn_EventScript_Twin2::
	lock
	faceplayer
	goto_if_set FLAG_HEALED_MOOMOO, Route39_Barn_EventScript_Twin2Healed
	msgbox Route39_Barn_Text_TwinSick
	goto Route39_Barn_EventScript_Twin2Turn
Route39_Barn_EventScript_Twin2Healed::
	msgbox Route39_Barn_Text_TwinFeeding
Route39_Barn_EventScript_Twin2Turn::
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

@ The sick MILTANK. Once the farmer has told you about her, each ORAN BERRY
@ given counts in VAR_MOOMOO_BERRIES; the third heals her (Crystal: seven BERRIES; no berry trees yet).
Route39_Barn_EventScript_Moomoo::
	lock
	goto_if_set FLAG_HEALED_MOOMOO, Route39_Barn_EventScript_MoomooHappy
	msgbox Route39_Barn_Text_WeakMoo
	playmoncry SPECIES_MILTANK, CRY_MODE_WEAK
	waitmoncry
	msgbox Route39_Barn_Text_CryIsWeak
	goto_if_unset FLAG_TALKED_TO_FARMER_ABOUT_MOOMOO, Route39_Barn_EventScript_MoomooEnd
	msgbox Route39_Barn_Text_AskGiveBerry, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route39_Barn_EventScript_MoomooRefused
	checkitem ITEM_ORAN_BERRY
	goto_if_eq VAR_RESULT, FALSE, Route39_Barn_EventScript_MoomooNoBerries
	removeitem ITEM_ORAN_BERRY
	addvar VAR_MOOMOO_BERRIES, 1
	goto_if_ge VAR_MOOMOO_BERRIES, 3, Route39_Barn_EventScript_MoomooHealed
	msgbox Route39_Barn_Text_GaveBerry
	goto_if_eq VAR_MOOMOO_BERRIES, 2, Route39_Barn_EventScript_MoomooHealthier
	release
	end

Route39_Barn_EventScript_MoomooHealthier::
	msgbox Route39_Barn_Text_LittleHealthier
	release
	end

Route39_Barn_EventScript_MoomooHealed::
	playfanfare MUS_HEAL
	msgbox Route39_Barn_Text_GaveBerry
	waitfanfare
	msgbox Route39_Barn_Text_TotallyHealthy
	setflag FLAG_HEALED_MOOMOO
	release
	end

Route39_Barn_EventScript_MoomooNoBerries::
	msgbox Route39_Barn_Text_NoBerries
	release
	end

Route39_Barn_EventScript_MoomooRefused::
	msgbox Route39_Barn_Text_Refused
	release
	end

Route39_Barn_EventScript_MoomooHappy::
	playmoncry SPECIES_MILTANK, CRY_MODE_NORMAL
	msgbox Route39_Barn_Text_HappyMoo
	waitmoncry
Route39_Barn_EventScript_MoomooEnd::
	release
	end
