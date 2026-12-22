RadioTower_2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, RadioTower_2F_OnTransition
	.byte 0

RadioTower_2F_OnTransition::
	call RadioTower_EventScript_HidePeople
	end

RadioTower_2F_EventScript_SuperNerd::
	msgbox RadioTower_2F_Text_SuperNerd, MSGBOX_NPC
	end

RadioTower_2F_EventScript_Teacher::
	goto_if_set FLAG_CLEARED_RADIO_TOWER, RadioTower_2F_EventScript_TeacherNormal
	goto_if_set FLAG_RADIO_TOWER_TAKEOVER, RadioTower_2F_EventScript_TeacherRockets
RadioTower_2F_EventScript_TeacherNormal::
	msgbox RadioTower_2F_Text_Teacher, MSGBOX_NPC
	end

RadioTower_2F_EventScript_TeacherRockets::
	msgbox RadioTower_2F_Text_TeacherRockets, MSGBOX_NPC
	end

RadioTower_2F_EventScript_GruntM4::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_4, RadioTower_2F_Text_GruntM4Seen, RadioTower_2F_Text_GruntM4Beaten
	msgbox RadioTower_2F_Text_GruntM4After, MSGBOX_AUTOCLOSE
	end

RadioTower_2F_EventScript_GruntM5::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_5, RadioTower_2F_Text_GruntM5Seen, RadioTower_2F_Text_GruntM5Beaten
	msgbox RadioTower_2F_Text_GruntM5After, MSGBOX_AUTOCLOSE
	end

RadioTower_2F_EventScript_GruntM6::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_6, RadioTower_2F_Text_GruntM6Seen, RadioTower_2F_Text_GruntM6Beaten
	msgbox RadioTower_2F_Text_GruntM6After, MSGBOX_AUTOCLOSE
	end

RadioTower_2F_EventScript_GruntF2::
	trainerbattle_single TRAINER_ROCKET_GRUNTF_2, RadioTower_2F_Text_GruntF2Seen, RadioTower_2F_Text_GruntF2Beaten
	msgbox RadioTower_2F_Text_GruntF2After, MSGBOX_AUTOCLOSE
	end

RadioTower_2F_EventScript_BlackBelt1::
	msgbox RadioTower_2F_Text_BlackBelt1, MSGBOX_NPC
	end

RadioTower_2F_EventScript_BlackBelt2::
	msgbox RadioTower_2F_Text_BlackBelt2, MSGBOX_NPC
	end

RadioTower_2F_EventScript_Jigglypuff::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_JIGGLYPUFF, CRY_MODE_NORMAL
	msgbox RadioTower_2F_Text_Jigglypuff
	waitmoncry
	release
	end

RadioTower_2F_EventScript_SalesSign::
	msgbox RadioTower_2F_Text_SalesSign, MSGBOX_SIGN
	end

RadioTower_2F_EventScript_OaksSign::
	msgbox RadioTower_2F_Text_OaksSign, MSGBOX_SIGN
	end
