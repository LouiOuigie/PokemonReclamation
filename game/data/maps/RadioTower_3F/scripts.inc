RadioTower_3F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, RadioTower_3F_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, RadioTower_3F_OnLoad
	.byte 0

RadioTower_3F_OnTransition::
	call RadioTower_EventScript_HidePeople
	end

RadioTower_3F_OnLoad::
	call_if_set FLAG_USED_KEYCARD, RadioTower_3F_EventScript_OpenShutter
	end

RadioTower_3F_EventScript_OpenShutter::
	setmetatile 15, 5, 0x2A8, TRUE
	setmetatile 15, 6, 0x2B0, TRUE
	setmetatile 16, 5, 0x371, FALSE
	setmetatile 16, 6, 0x282, FALSE
	setmetatile 17, 5, 0x2A9, TRUE
	setmetatile 17, 6, 0x2B1, TRUE
	return

RadioTower_3F_EventScript_SuperNerd::
	msgbox RadioTower_3F_Text_SuperNerd, MSGBOX_NPC
	end

RadioTower_3F_EventScript_GymGuide::
	goto_if_set FLAG_CLEARED_RADIO_TOWER, RadioTower_3F_EventScript_GymGuideNormal
	msgbox RadioTower_3F_Text_GymGuideRockets, MSGBOX_NPC
	end

RadioTower_3F_EventScript_GymGuideNormal::
	msgbox RadioTower_3F_Text_GymGuide, MSGBOX_NPC
	end

@ Crystal's TM11 SUNNY DAY is TM11 in Gen 3 too.
RadioTower_3F_EventScript_Cooltrainer::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM11_FROM_RADIO_TOWER, RadioTower_3F_EventScript_CooltrainerSunnyDay
	goto_if_set FLAG_CLEARED_RADIO_TOWER, RadioTower_3F_EventScript_CooltrainerHero
	goto_if_set FLAG_USED_KEYCARD, RadioTower_3F_EventScript_CooltrainerDirectorSafe
	msgbox RadioTower_3F_Text_SaveDirector
	release
	end

RadioTower_3F_EventScript_CooltrainerDirectorSafe::
	msgbox RadioTower_3F_Text_DirectorSafe
	release
	end

RadioTower_3F_EventScript_CooltrainerHero::
	msgbox RadioTower_3F_Text_Hero
	checkitemspace ITEM_TM11
	goto_if_eq VAR_RESULT, FALSE, RadioTower_3F_EventScript_CooltrainerNoRoom
	giveitem ITEM_TM11
	setflag FLAG_GOT_TM11_FROM_RADIO_TOWER
RadioTower_3F_EventScript_CooltrainerSunnyDay::
	msgbox RadioTower_3F_Text_SunnyDay
RadioTower_3F_EventScript_CooltrainerNoRoom::
	release
	end

RadioTower_3F_EventScript_GruntM7::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_7, RadioTower_3F_Text_GruntM7Seen, RadioTower_3F_Text_GruntM7Beaten
	msgbox RadioTower_3F_Text_GruntM7After, MSGBOX_AUTOCLOSE
	end

RadioTower_3F_EventScript_GruntM8::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_8, RadioTower_3F_Text_GruntM8Seen, RadioTower_3F_Text_GruntM8Beaten
	msgbox RadioTower_3F_Text_GruntM8After, MSGBOX_AUTOCLOSE
	end

RadioTower_3F_EventScript_GruntM9::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_9, RadioTower_3F_Text_GruntM9Seen, RadioTower_3F_Text_GruntM9Beaten
	msgbox RadioTower_3F_Text_GruntM9After, MSGBOX_AUTOCLOSE
	end

RadioTower_3F_EventScript_Marc::
	trainerbattle_single TRAINER_SCIENTIST_MARC, RadioTower_3F_Text_MarcSeen, RadioTower_3F_Text_MarcBeaten
	msgbox RadioTower_3F_Text_MarcAfter, MSGBOX_AUTOCLOSE
	end

RadioTower_3F_EventScript_PersonnelSign::
	msgbox RadioTower_3F_Text_PersonnelSign, MSGBOX_SIGN
	end

RadioTower_3F_EventScript_KeycardSlot::
	lockall
	msgbox RadioTower_3F_Text_KeycardSlot
	goto_if_set FLAG_USED_KEYCARD, RadioTower_3F_EventScript_KeycardSlotEnd
	checkitem ITEM_KEYCARD
	goto_if_eq VAR_RESULT, FALSE, RadioTower_3F_EventScript_KeycardSlotEnd
	msgbox RadioTower_3F_Text_InsertedKeycard
	playse SE_DOOR
	setflag FLAG_USED_KEYCARD
	call RadioTower_3F_EventScript_OpenShutter
	special DrawWholeMapView
	waitse
RadioTower_3F_EventScript_KeycardSlotEnd::
	releaseall
	end
