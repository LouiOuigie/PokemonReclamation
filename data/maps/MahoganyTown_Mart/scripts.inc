MahoganyTown_Mart_MapScripts::
	.byte 0

MahoganyTown_Mart_EventScript_Pharmacist::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart MahoganyTown_Mart_EventScript_Pharmacist_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
MahoganyTown_Mart_EventScript_Pharmacist_Items::
	.2byte ITEM_TINY_MUSHROOM
	.2byte ITEM_POKE_BALL
	.2byte ITEM_POTION
	.2byte ITEM_NONE
	release
	end

MahoganyTown_Mart_EventScript_BlackBelt::
	msgbox MahoganyTown_Mart_Text_BlackBelt, MSGBOX_NPC
	end
