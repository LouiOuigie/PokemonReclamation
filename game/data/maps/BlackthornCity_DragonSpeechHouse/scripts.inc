BlackthornCity_DragonSpeechHouse_MapScripts::
	.byte 0

BlackthornCity_DragonSpeechHouse_EventScript_Granny::
	msgbox BlackthornCity_DragonSpeechHouse_Text_Granny, MSGBOX_NPC
	end

BlackthornCity_DragonSpeechHouse_EventScript_Dratini::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_DRATINI, CRY_MODE_NORMAL
	msgbox BlackthornCity_DragonSpeechHouse_Text_Dratini
	waitmoncry
	release
	end
