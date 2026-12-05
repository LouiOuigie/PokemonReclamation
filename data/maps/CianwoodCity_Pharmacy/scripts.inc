CianwoodCity_Pharmacy_MapScripts::
	.byte 0

@ The pharmacist gives the SECRETPOTION once Jasmine has explained AMPHY's sickness; otherwise
@ (and afterwards) he sells medicine, Crystal's MART_CIANWOOD.
CianwoodCity_Pharmacy_EventScript_Pharmacist::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_GOT_SECRETPOTION, CianwoodCity_Pharmacy_EventScript_PharmacistMart
	goto_if_unset FLAG_JASMINE_EXPLAINED_AMPHYS_SICKNESS, CianwoodCity_Pharmacy_EventScript_PharmacistMart
	msgbox CianwoodCity_Pharmacy_Text_Give
	giveitem ITEM_SECRETPOTION
	setflag FLAG_GOT_SECRETPOTION
	msgbox CianwoodCity_Pharmacy_Text_Describe
	release
	end

CianwoodCity_Pharmacy_EventScript_PharmacistMart::
	message Text_MayIHelpYou
	waitmessage
	pokemart CianwoodCity_Pharmacy_EventScript_Pharmacist_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
CianwoodCity_Pharmacy_EventScript_Pharmacist_Items::
	.2byte ITEM_POTION
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_NONE
	release
	end
