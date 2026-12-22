RadioTower_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, RadioTower_1F_OnTransition
	.byte 0

RadioTower_1F_OnTransition::
	call RadioTower_EventScript_HidePeople
	end

@ Who is about, as temporary flags each map's people use (see .reclamation/radiotower_events.py):
@ TEMP_1 hides the Rockets, TEMP_2 those away during the takeover, TEMP_3 those who come only
@ after it, TEMP_4 those there only before it.
RadioTower_EventScript_HidePeople::
	goto_if_set FLAG_CLEARED_RADIO_TOWER, RadioTower_EventScript_HidePeopleAfter
	goto_if_set FLAG_RADIO_TOWER_TAKEOVER, RadioTower_EventScript_HidePeopleDuring
	setflag FLAG_TEMP_1
	setflag FLAG_TEMP_3
	return

RadioTower_EventScript_HidePeopleDuring::
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	return

RadioTower_EventScript_HidePeopleAfter::
	setflag FLAG_TEMP_1
	setflag FLAG_TEMP_4
	return

RadioTower_1F_EventScript_Receptionist::
	goto_if_set FLAG_CLEARED_RADIO_TOWER, RadioTower_1F_EventScript_ReceptionistWelcome
	goto_if_set FLAG_RADIO_TOWER_TAKEOVER, RadioTower_1F_EventScript_ReceptionistNoTours
RadioTower_1F_EventScript_ReceptionistWelcome::
	msgbox RadioTower_1F_Text_ReceptionistWelcome, MSGBOX_NPC
	end

RadioTower_1F_EventScript_ReceptionistNoTours::
	msgbox RadioTower_1F_Text_ReceptionistNoTours, MSGBOX_NPC
	end

RadioTower_1F_EventScript_Lass::
	msgbox RadioTower_1F_Text_Lass, MSGBOX_NPC
	end

RadioTower_1F_EventScript_Youngster::
	msgbox RadioTower_1F_Text_Youngster, MSGBOX_NPC
	end

RadioTower_1F_EventScript_GruntM3::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_3, RadioTower_1F_Text_GruntM3Seen, RadioTower_1F_Text_GruntM3Beaten
	msgbox RadioTower_1F_Text_GruntM3After, MSGBOX_AUTOCLOSE
	end

RadioTower_1F_EventScript_Directory::
	msgbox RadioTower_1F_Text_Directory, MSGBOX_SIGN
	end
