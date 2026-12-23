LakeOfRage_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, LakeOfRage_OnTransition
	.byte 0

LakeOfRage_OnTransition::
	call_if_unset FLAG_CLEARED_ROCKET_HIDEOUT, LakeOfRage_EventScript_HideCivilians
	call_if_unset FLAG_SAW_RED_GYARADOS, LakeOfRage_EventScript_HideLance
	end

LakeOfRage_EventScript_HideCivilians::
	setflag FLAG_HIDE_LAKE_OF_RAGE_CIVILIANS
	return

LakeOfRage_EventScript_HideLance::
	setflag FLAG_HIDE_LAKE_OF_RAGE_LANCE
	return

LakeOfRage_EventScript_Andre::
	trainerbattle_single TRAINER_FISHERMAN_ANDRE, LakeOfRage_Text_AndreIntro, LakeOfRage_Text_AndreDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, LakeOfRage_EventScript_AndreRematch
	msgbox LakeOfRage_Text_AndrePostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_AndreRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_ANDRE, LakeOfRage_Text_AndreIntro, LakeOfRage_Text_AndreDefeat
	msgbox LakeOfRage_Text_AndrePostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_Raymond::
	trainerbattle_single TRAINER_FISHERMAN_RAYMOND, LakeOfRage_Text_RaymondIntro, LakeOfRage_Text_RaymondDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, LakeOfRage_EventScript_RaymondRematch
	msgbox LakeOfRage_Text_RaymondPostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_RaymondRematch::
	trainerbattle_rematch TRAINER_FISHERMAN_RAYMOND, LakeOfRage_Text_RaymondIntro, LakeOfRage_Text_RaymondDefeat
	msgbox LakeOfRage_Text_RaymondPostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_Aaron::
	trainerbattle_single TRAINER_COOLTRAINER_AARON, LakeOfRage_Text_AaronIntro, LakeOfRage_Text_AaronDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, LakeOfRage_EventScript_AaronRematch
	msgbox LakeOfRage_Text_AaronPostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_AaronRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_AARON, LakeOfRage_Text_AaronIntro, LakeOfRage_Text_AaronDefeat
	msgbox LakeOfRage_Text_AaronPostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_Lois::
	trainerbattle_single TRAINER_COOLTRAINER_LOIS, LakeOfRage_Text_LoisIntro, LakeOfRage_Text_LoisDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, LakeOfRage_EventScript_LoisRematch
	msgbox LakeOfRage_Text_LoisPostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_LoisRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_LOIS, LakeOfRage_Text_LoisIntro, LakeOfRage_Text_LoisDefeat
	msgbox LakeOfRage_Text_LoisPostBattle, MSGBOX_AUTOCLOSE
	end

LakeOfRage_EventScript_Gramps::
	goto_if_set FLAG_CLEARED_ROCKET_HIDEOUT, LakeOfRage_EventScript_GrampsAfter
	msgbox LakeOfRage_Text_Gramps, MSGBOX_NPC
	end

LakeOfRage_EventScript_GrampsAfter::
	msgbox LakeOfRage_Text_GrampsAfter, MSGBOX_NPC
	end

LakeOfRage_EventScript_SuperNerd::
	msgbox LakeOfRage_Text_SuperNerd, MSGBOX_NPC
	end

LakeOfRage_EventScript_CooltrainerF::
	msgbox LakeOfRage_Text_CooltrainerF, MSGBOX_NPC
	end

LakeOfRage_EventScript_Sign::
	msgbox LakeOfRage_Text_Sign, MSGBOX_SIGN
	end

LakeOfRage_EventScript_MagikarpHouseSign::
	msgbox LakeOfRage_Text_MagikarpHouseSign, MSGBOX_SIGN
	end

@ ---- The RED GYARADOS: shiny (special MakeScriptedWildMonShiny), level 42 (the project owner's
@ choice; Crystal's is 30), catchable. Hidden after the battle, however it ends but a loss (a loss
@ whites out before this script goes on: it stays for another try). ----
LakeOfRage_EventScript_RedGyarados::
	lock
	msgbox LakeOfRage_Text_GyaradosCry
	closemessage
	setwildbattle SPECIES_GYARADOS, 42
	special MakeScriptedWildMonShiny
	waitse
	playmoncry SPECIES_GYARADOS, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	dowildbattle
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	removeobject LOCALID_LAKE_OF_RAGE_RED_GYARADOS
	setflag FLAG_HIDE_LAKE_OF_RAGE_RED_GYARADOS
	setflag FLAG_SAW_RED_GYARADOS
	giveitem_msg LakeOfRage_Text_GotRedScale, ITEM_RED_SCALE
	clearflag FLAG_HIDE_LAKE_OF_RAGE_LANCE
	addobject LOCALID_LAKE_OF_RAGE_LANCE
	release
	end

@ ---- Lance: he asks for help; YES, and he flies off on his DRAGONITE (special NpcFlyAway: the
@ player's Fly sequence) to meet the player in MAHOGANY TOWN
@ (FLAG_DECIDED_TO_HELP_LANCE). NO, and he asks again next time. ----
LakeOfRage_EventScript_Lance::
	lock
	goto_if_set FLAG_REFUSED_TO_HELP_LANCE, LakeOfRage_EventScript_LanceAskAgain
	msgbox LakeOfRage_Text_LanceForcedToEvolve
	applymovement LOCALID_LAKE_OF_RAGE_LANCE, Common_Movement_FacePlayer
	waitmovement 0
	msgbox LakeOfRage_Text_LanceIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, LakeOfRage_EventScript_LanceRefused
LakeOfRage_EventScript_LanceAgreed::
	msgbox LakeOfRage_Text_LanceRadioSignal
	closemessage
	setvar VAR_0x8004, LOCALID_LAKE_OF_RAGE_LANCE
	setvar VAR_0x8005, SPECIES_DRAGONITE
	special NpcFlyAway
	waitstate
	removeobject LOCALID_LAKE_OF_RAGE_LANCE
	setflag FLAG_HIDE_LAKE_OF_RAGE_LANCE
	setflag FLAG_DECIDED_TO_HELP_LANCE
	setvar VAR_MAP_SCENE_MAHOGANY_MART, 1
	release
	end

LakeOfRage_EventScript_LanceRefused::
	msgbox LakeOfRage_Text_LanceRefused
	setflag FLAG_REFUSED_TO_HELP_LANCE
	release
	end

LakeOfRage_EventScript_LanceAskAgain::
	faceplayer
	msgbox LakeOfRage_Text_LanceAskHelp, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, LakeOfRage_EventScript_LanceRefused
	goto LakeOfRage_EventScript_LanceAgreed

@ ---- Wesley of Wednesday, here every day (no clock yet): the BLACK BELT. ----
LakeOfRage_EventScript_Wesley::
	lock
	faceplayer
	goto_if_set FLAG_GOT_BLACK_BELT_FROM_WESLEY, LakeOfRage_EventScript_WesleyDone
	goto_if_set FLAG_MET_WESLEY, LakeOfRage_EventScript_WesleyGift
	msgbox LakeOfRage_Text_MeetWesley
	setflag FLAG_MET_WESLEY
LakeOfRage_EventScript_WesleyGift::
	msgbox LakeOfRage_Text_WesleyGivesGift
	checkitemspace ITEM_BLACK_BELT
	goto_if_eq VAR_RESULT, FALSE, LakeOfRage_EventScript_WesleyNoRoom
	giveitem ITEM_BLACK_BELT
	setflag FLAG_GOT_BLACK_BELT_FROM_WESLEY
	msgbox LakeOfRage_Text_WesleyGaveGift
	release
	end

LakeOfRage_EventScript_WesleyDone::
	msgbox LakeOfRage_Text_WesleyWednesday
	release
	end

LakeOfRage_EventScript_WesleyNoRoom::
	msgbox LakeOfRage_Text_WesleyNoRoom
	release
	end
