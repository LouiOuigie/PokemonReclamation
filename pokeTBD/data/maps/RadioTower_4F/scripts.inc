RadioTower_4F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, RadioTower_4F_OnTransition
	.byte 0

RadioTower_4F_OnTransition::
	call RadioTower_EventScript_HidePeople
	end

RadioTower_4F_EventScript_Fisher::
	msgbox RadioTower_4F_Text_Fisher, MSGBOX_NPC
	end

@ DJ MARY; her PINK BOW (not in Gen 3) stays out.
RadioTower_4F_EventScript_Mary::
	goto_if_set FLAG_CLEARED_RADIO_TOWER, RadioTower_4F_EventScript_MaryAfter
	msgbox RadioTower_4F_Text_Mary, MSGBOX_NPC
	end

RadioTower_4F_EventScript_MaryAfter::
	msgbox RadioTower_4F_Text_MaryAfter, MSGBOX_NPC
	end

RadioTower_4F_EventScript_Meowth::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_MEOWTH, CRY_MODE_NORMAL
	msgbox RadioTower_4F_Text_Meowth
	waitmoncry
	release
	end

RadioTower_4F_EventScript_GruntM10::
	trainerbattle_single TRAINER_ROCKET_GRUNTM_10, RadioTower_4F_Text_GruntM10Seen, RadioTower_4F_Text_GruntM10Beaten
	msgbox RadioTower_4F_Text_GruntM10After, MSGBOX_AUTOCLOSE
	end

RadioTower_4F_EventScript_Executive::
	trainerbattle_single TRAINER_ROCKET_EXECUTIVE_TOWER_4F, RadioTower_4F_Text_ExecutiveSeen, RadioTower_4F_Text_ExecutiveBeaten
	msgbox RadioTower_4F_Text_ExecutiveAfter, MSGBOX_AUTOCLOSE
	end

RadioTower_4F_EventScript_GruntF4::
	trainerbattle_single TRAINER_ROCKET_GRUNTF_4, RadioTower_4F_Text_GruntF4Seen, RadioTower_4F_Text_GruntF4Beaten
	msgbox RadioTower_4F_Text_GruntF4After, MSGBOX_AUTOCLOSE
	end

RadioTower_4F_EventScript_Rich::
	trainerbattle_single TRAINER_SCIENTIST_RICH, RadioTower_4F_Text_RichSeen, RadioTower_4F_Text_RichBeaten
	msgbox RadioTower_4F_Text_RichAfter, MSGBOX_AUTOCLOSE
	end
