Route26_HealHouse_MapScripts::
	.byte 0

Route26_HealHouse_EventScript_Teacher::
	lock
	faceplayer
	msgbox Route26_HealHouse_Text_RestAWhile
	closemessage
	call EventScript_OutOfCenterPartyHeal
	msgbox Route26_HealHouse_Text_KeepAtIt
	release
	end
