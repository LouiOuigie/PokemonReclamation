GoldenrodCity_DepartmentStore_2F_MapScripts::
	.byte 0

GoldenrodCity_DepartmentStore_2F_EventScript_ClerkMedicine::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart GoldenrodCity_DepartmentStore_2F_EventScript_ClerkMedicine_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
GoldenrodCity_DepartmentStore_2F_EventScript_ClerkMedicine_Items::
	.2byte ITEM_POTION
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_NONE
	release
	end

GoldenrodCity_DepartmentStore_2F_EventScript_ClerkBalls::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart GoldenrodCity_DepartmentStore_2F_EventScript_ClerkBalls_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
GoldenrodCity_DepartmentStore_2F_EventScript_ClerkBalls_Items::
	.2byte ITEM_POKE_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_REPEL
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_POKE_DOLL
	.2byte ITEM_NONE
	release
	end

GoldenrodCity_DepartmentStore_2F_EventScript_Youngster::
	msgbox GoldenrodCity_DepartmentStore_2F_Text_Youngster, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_2F_EventScript_CooltrainerF::
	msgbox GoldenrodCity_DepartmentStore_2F_Text_CooltrainerF, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_2F_EventScript_Gentleman::
	msgbox GoldenrodCity_DepartmentStore_2F_Text_Gentleman, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_2F_EventScript_FloorSign::
	msgbox GoldenrodCity_DepartmentStore_2F_Text_FloorSign, MSGBOX_SIGN
	end
