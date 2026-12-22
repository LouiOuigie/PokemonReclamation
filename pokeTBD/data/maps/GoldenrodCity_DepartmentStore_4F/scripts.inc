GoldenrodCity_DepartmentStore_4F_MapScripts::
	.byte 0

GoldenrodCity_DepartmentStore_4F_EventScript_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart GoldenrodCity_DepartmentStore_4F_EventScript_Clerk_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
GoldenrodCity_DepartmentStore_4F_EventScript_Clerk_Items::
	.2byte ITEM_PROTEIN
	.2byte ITEM_IRON
	.2byte ITEM_CARBOS
	.2byte ITEM_CALCIUM
	.2byte ITEM_HP_UP
	.2byte ITEM_FIRE_STONE @ the project owner's choice: the four stones Celadon sells
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_WATER_STONE
	.2byte ITEM_LEAF_STONE
	.2byte ITEM_SUN_STONE @ the project owner's choice, 2026-12-15: Gen 2's stone
	.2byte ITEM_NONE
	release
	end

GoldenrodCity_DepartmentStore_4F_EventScript_CooltrainerM::
	msgbox GoldenrodCity_DepartmentStore_4F_Text_CooltrainerM, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_4F_EventScript_BugCatcher::
	msgbox GoldenrodCity_DepartmentStore_4F_Text_BugCatcher, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_4F_EventScript_GameboyKid::
	msgbox GoldenrodCity_DepartmentStore_4F_Text_GameboyKid, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_4F_EventScript_FloorSign::
	msgbox GoldenrodCity_DepartmentStore_4F_Text_FloorSign, MSGBOX_SIGN
	end
