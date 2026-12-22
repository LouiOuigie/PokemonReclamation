BlackthornCity_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, BlackthornCity_OnTransition
	.byte 0

@ Clair's student keeps the Gym door until the Radio Tower is cleared (Crystal: Clair is away at
@ the DRAGON'S DEN until then); then he stands aside.
BlackthornCity_OnTransition::
	goto_if_unset FLAG_CLEARED_RADIO_TOWER, BlackthornCity_EventScript_End
	setobjectxyperm LOCALID_BLACKTHORN_SUPER_NERD, 18, 13
BlackthornCity_EventScript_End::
	end

BlackthornCity_EventScript_SuperNerd::
	lock
	faceplayer
	goto_if_set FLAG_JOHTO_BADGE08_GET, BlackthornCity_EventScript_SuperNerdBeatClair
	goto_if_set FLAG_CLEARED_RADIO_TOWER, BlackthornCity_EventScript_SuperNerdClairIn
	msgbox BlackthornCity_Text_ClairIsOut
	release
	end

BlackthornCity_EventScript_SuperNerdClairIn::
	msgbox BlackthornCity_Text_ClairIsIn
	release
	end

BlackthornCity_EventScript_SuperNerdBeatClair::
	msgbox BlackthornCity_Text_ClairIsBeaten
	release
	end

BlackthornCity_EventScript_Gramps::
	msgbox BlackthornCity_Text_GrampsRefusesEntry, MSGBOX_NPC
	end

BlackthornCity_EventScript_BlackBelt::
	lock
	faceplayer
	goto_if_set FLAG_CLEARED_RADIO_TOWER, BlackthornCity_EventScript_BlackBeltCleared
	msgbox BlackthornCity_Text_WeirdRadio
	release
	end

BlackthornCity_EventScript_BlackBeltCleared::
	msgbox BlackthornCity_Text_VoicesInMyHead
	release
	end

BlackthornCity_EventScript_CooltrainerF1::
	msgbox BlackthornCity_Text_CooltrainerF1, MSGBOX_NPC
	end

BlackthornCity_EventScript_Youngster::
	msgbox BlackthornCity_Text_Youngster, MSGBOX_NPC
	end

BlackthornCity_EventScript_CooltrainerF2::
	msgbox BlackthornCity_Text_CooltrainerF2, MSGBOX_NPC
	end

BlackthornCity_EventScript_CitySign::
	msgbox BlackthornCity_Text_CitySign, MSGBOX_SIGN
	end

BlackthornCity_EventScript_GymSign::
	msgbox BlackthornCity_Text_GymSign, MSGBOX_SIGN
	end

BlackthornCity_EventScript_MoveDeleterSign::
	msgbox BlackthornCity_Text_MoveDeleterSign, MSGBOX_SIGN
	end

BlackthornCity_EventScript_DragonsDenSign::
	msgbox BlackthornCity_Text_DragonsDenSign, MSGBOX_SIGN
	end

BlackthornCity_EventScript_TrainerTips::
	msgbox BlackthornCity_Text_TrainerTips, MSGBOX_SIGN
	end

@ ---- Santos of Saturday, here every day (no clock yet): the SPELL TAG. ----
BlackthornCity_EventScript_Santos::
	lock
	faceplayer
	goto_if_set FLAG_GOT_SPELL_TAG_FROM_SANTOS, BlackthornCity_EventScript_SantosDone
	goto_if_set FLAG_MET_SANTOS, BlackthornCity_EventScript_SantosGift
	msgbox BlackthornCity_Text_MeetSantos
	setflag FLAG_MET_SANTOS
BlackthornCity_EventScript_SantosGift::
	msgbox BlackthornCity_Text_SantosGivesGift
	checkitemspace ITEM_SPELL_TAG
	goto_if_eq VAR_RESULT, FALSE, BlackthornCity_EventScript_SantosNoRoom
	giveitem ITEM_SPELL_TAG
	setflag FLAG_GOT_SPELL_TAG_FROM_SANTOS
	msgbox BlackthornCity_Text_SantosGaveGift
	release
	end

BlackthornCity_EventScript_SantosDone::
	msgbox BlackthornCity_Text_SantosSaturday
	release
	end

BlackthornCity_EventScript_SantosNoRoom::
	msgbox BlackthornCity_Text_SantosNoRoom
	release
	end
