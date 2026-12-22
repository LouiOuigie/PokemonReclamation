BlackthornCity_Mart_MapScripts::
	.byte 0

BlackthornCity_Mart_EventScript_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart BlackthornCity_Mart_EventScript_Clerk_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
BlackthornCity_Mart_EventScript_Clerk_Items::
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_X_DEFEND
	.2byte ITEM_X_ATTACK
	.2byte ITEM_NONE
	release
	end

BlackthornCity_Mart_EventScript_CooltrainerM::
	msgbox BlackthornCity_Mart_Text_CooltrainerM, MSGBOX_NPC
	end

BlackthornCity_Mart_EventScript_BlackBelt::
	msgbox BlackthornCity_Mart_Text_BlackBelt, MSGBOX_NPC
	end
