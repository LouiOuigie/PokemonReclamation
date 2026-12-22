NewBarkTown_GoldsHouse_1F_MapScripts::
	.byte 0

NewBarkTown_GoldsHouse_1F_EventScript_Mom::
	lock
	faceplayer
	goto_if_unset FLAG_HIDE_GOLD_AT_HOME, NewBarkTown_GoldsHouse_1F_EventScript_MomBeforeGoldLeaves
	msgbox NewBarkTown_GoldsHouse_1F_Text_GoldSetOffOnJourney
	release
	end

NewBarkTown_GoldsHouse_1F_EventScript_MomBeforeGoldLeaves::
	msgbox NewBarkTown_GoldsHouse_1F_Text_GoldGetsHisPokemonToday
	release
	end

@ Gold is home until he collects his starter in Elm's lab.
NewBarkTown_GoldsHouse_1F_EventScript_Gold::
	msgbox NewBarkTown_GoldsHouse_1F_Text_GoldAtHome, MSGBOX_NPC
	end

NewBarkTown_GoldsHouse_1F_EventScript_TV::
	msgbox NewBarkTown_GoldsHouse_1F_Text_TV, MSGBOX_SIGN
	end
