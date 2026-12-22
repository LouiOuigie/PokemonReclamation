IcePath_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IcePath_1F_OnTransition
	.byte 0

@ B2F's four boulders are hidden until their twins on B1F fall through the holes (FireRed's
@ mechanism clears the flag): hide them once, the first time the player comes in.
IcePath_1F_OnTransition::
	goto_if_set FLAG_ICE_PATH_BOULDERS_READY, IcePath_1F_EventScript_End
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_1
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_2
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_3
	setflag FLAG_HIDE_ICE_PATH_B2F_BOULDER_4
	setflag FLAG_ICE_PATH_BOULDERS_READY
IcePath_1F_EventScript_End::
	end
