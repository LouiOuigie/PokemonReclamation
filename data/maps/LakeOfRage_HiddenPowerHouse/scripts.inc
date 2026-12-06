LakeOfRage_HiddenPowerHouse_MapScripts::
	.byte 0

@ ---- TM10 HIDDEN POWER, as in Crystal (FireRed's TM10 is HIDDEN POWER too). ----
LakeOfRage_HiddenPowerHouse_EventScript_HiddenPowerGuy::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TM10_FROM_HIDDEN_POWER_HOUSE, LakeOfRage_HiddenPowerHouse_EventScript_HiddenPowerGuyDone
	msgbox LakeOfRage_HiddenPowerHouse_Text_Guy1
	checkitemspace ITEM_TM10
	goto_if_eq VAR_RESULT, FALSE, LakeOfRage_HiddenPowerHouse_EventScript_HiddenPowerGuyEnd
	giveitem ITEM_TM10
	setflag FLAG_GOT_TM10_FROM_HIDDEN_POWER_HOUSE
	msgbox LakeOfRage_HiddenPowerHouse_Text_Guy2
LakeOfRage_HiddenPowerHouse_EventScript_HiddenPowerGuyEnd::
	release
	end

LakeOfRage_HiddenPowerHouse_EventScript_HiddenPowerGuyDone::
	msgbox LakeOfRage_HiddenPowerHouse_Text_Guy3
	release
	end
