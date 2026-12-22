AzaleaTown_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, AzaleaTown_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	map_script MAP_SCRIPT_ON_FRAME_TABLE, AzaleaTown_PokemonCenter_1F_OnFrame
	.byte 0

@ After losing to Executive Max in Slowpoke Well, the player comes to here.
AzaleaTown_PokemonCenter_1F_OnFrame::
	map_script_2 VAR_MAP_SCENE_AZALEA_TOWN, 2, AzaleaTown_PokemonCenter_1F_EventScript_WakeUp
	.2byte 0

AzaleaTown_PokemonCenter_1F_EventScript_WakeUp::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox AzaleaTown_PokemonCenter_1F_Text_WakeUp
	closemessage
	setvar VAR_MAP_SCENE_AZALEA_TOWN, 3
	releaseall
	end

AzaleaTown_PokemonCenter_1F_OnTransition::
	setrespawn HEAL_LOCATION_AZALEA_TOWN
	end

AzaleaTown_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse
	release
	end

AzaleaTown_PokemonCenter_1F_EventScript_Gentleman::
	msgbox AzaleaTown_PokemonCenter_1F_Text_HMMoves, MSGBOX_NPC
	end

AzaleaTown_PokemonCenter_1F_EventScript_FishingGuru::
	msgbox AzaleaTown_PokemonCenter_1F_Text_BillsPC, MSGBOX_NPC
	end

@ PROF. ELM's aide with the EXP. SHARE (from VIOLET's scene to here, the project owner, 2026-12-22:
@ one gift at a time). He stays, with a word about it.
AzaleaTown_PokemonCenter_1F_EventScript_ElmsAide::
	lock
	faceplayer
	textcolor NPC_TEXT_COLOR_MALE
	goto_if_set FLAG_GOT_EXP_SHARE_IN_AZALEA, AzaleaTown_PokemonCenter_1F_EventScript_ElmsAideAfter
	msgbox AzaleaTown_PokemonCenter_1F_Text_ElmsAideGive
	checkitemspace ITEM_EXP_SHARE
	goto_if_eq VAR_RESULT, FALSE, AzaleaTown_PokemonCenter_1F_EventScript_ElmsAideNoRoom
	giveitem ITEM_EXP_SHARE
	setflag FLAG_GOT_EXP_SHARE_IN_AZALEA
	textcolor NPC_TEXT_COLOR_MALE
AzaleaTown_PokemonCenter_1F_EventScript_ElmsAideAfter::
	msgbox AzaleaTown_PokemonCenter_1F_Text_ElmsAideExplain
	release
	end

AzaleaTown_PokemonCenter_1F_EventScript_ElmsAideNoRoom::
	msgbox AzaleaTown_PokemonCenter_1F_Text_ElmsAideNoRoom
	release
	end
