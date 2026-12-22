GoldenrodCity_DepartmentStore_3F_MapScripts::
	.byte 0

GoldenrodCity_DepartmentStore_3F_EventScript_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart GoldenrodCity_DepartmentStore_3F_EventScript_Clerk_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
GoldenrodCity_DepartmentStore_3F_EventScript_Clerk_Items::
	.2byte ITEM_X_SPEED
	.2byte ITEM_X_SPECIAL
	.2byte ITEM_X_DEFEND
	.2byte ITEM_X_ATTACK
	.2byte ITEM_DIRE_HIT
	.2byte ITEM_GUARD_SPEC
	.2byte ITEM_X_ACCURACY
	.2byte ITEM_NONE
	release
	end

GoldenrodCity_DepartmentStore_3F_EventScript_SuperNerd::
	msgbox GoldenrodCity_DepartmentStore_3F_Text_SuperNerd, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_3F_EventScript_Rocker::
	msgbox GoldenrodCity_DepartmentStore_3F_Text_Rocker, MSGBOX_NPC
	end

GoldenrodCity_DepartmentStore_3F_EventScript_FloorSign::
	msgbox GoldenrodCity_DepartmentStore_3F_Text_FloorSign, MSGBOX_SIGN
	end
