CianwoodCity_MapScripts::
	.byte 0

CianwoodCity_EventScript_Youngster::
	msgbox CianwoodCity_Text_Youngster, MSGBOX_NPC
	end

CianwoodCity_EventScript_PokefanM::
	msgbox CianwoodCity_Text_PokefanM, MSGBOX_NPC
	end

CianwoodCity_EventScript_Lass::
	msgbox CianwoodCity_Text_Lass, MSGBOX_NPC
	end

CianwoodCity_EventScript_Sign::
	msgbox CianwoodCity_Text_Sign, MSGBOX_SIGN
	end

CianwoodCity_EventScript_GymSign::
	msgbox CianwoodCity_Text_GymSign, MSGBOX_SIGN
	end

CianwoodCity_EventScript_PharmacySign::
	msgbox CianwoodCity_Text_PharmacySign, MSGBOX_SIGN
	end

CianwoodCity_EventScript_PhotoStudioSign::
	msgbox CianwoodCity_Text_PhotoStudioSign, MSGBOX_SIGN
	end

CianwoodCity_EventScript_SeerSign::
	msgbox CianwoodCity_Text_SeerSign, MSGBOX_SIGN
	end

@ Her own flag: a player who was given FLY in KANTO (FLAG_GOT_HM02) lost it in the Theft.
CianwoodCity_EventScript_ChucksWife::
	lock
	faceplayer
	goto_if_set FLAG_GOT_HM02_FROM_CHUCKS_WIFE, CianwoodCity_EventScript_ChucksWifeGotFly
	msgbox CianwoodCity_Text_EasierToFly
	goto_if_set FLAG_JOHTO_BADGE05_GET, CianwoodCity_EventScript_ChucksWifeBeatChuck
	msgbox CianwoodCity_Text_BeatChuck
	release
	end

CianwoodCity_EventScript_ChucksWifeBeatChuck::
	msgbox CianwoodCity_Text_GiveHM
	checkitemspace ITEM_HM02
	goto_if_eq VAR_RESULT, FALSE, EventScript_BagIsFull
	giveitem ITEM_HM02
	setflag FLAG_GOT_HM02_FROM_CHUCKS_WIFE
	msgbox CianwoodCity_Text_FlySpeech
CianwoodCity_EventScript_ChucksWifeGotFly::
	msgbox CianwoodCity_Text_Chubby
	release
	end

@ Suicune comes back after Route 36's sighting (VAR_MAP_SCENE_CIANWOOD_CITY 2): the same scene,
@ without Eusine.
CianwoodCity_EventScript_SuicuneAgain::
CianwoodCity_EventScript_Suicune::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	playse SE_WARP_OUT
	applymovement LOCALID_CIANWOOD_CITY_SUICUNE, CianwoodCity_Movement_SuicuneApproach
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	delay 15
	playse SE_WARP_OUT
	applymovement LOCALID_CIANWOOD_CITY_SUICUNE, CianwoodCity_Movement_SuicuneDepart
	waitmovement 0
	removeobject LOCALID_CIANWOOD_CITY_SUICUNE
	setflag FLAG_HIDE_CIANWOOD_CITY_SUICUNE
	goto_if_eq VAR_MAP_SCENE_CIANWOOD_CITY, 2, CianwoodCity_EventScript_SuicuneGoneAgain
	setvar VAR_MAP_SCENE_CIANWOOD_CITY, 1
	delay 10
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	clearflag FLAG_HIDE_CIANWOOD_CITY_EUSINE
	addobject LOCALID_CIANWOOD_CITY_EUSINE
	applymovement LOCALID_CIANWOOD_CITY_EUSINE, CianwoodCity_Movement_EusineApproach
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox CianwoodCity_Text_Eusine
	@ Crystal's one battle with EUSINE (the project owner, 2026-12-06; once: this is the first sighting)
	trainerbattle_no_intro TRAINER_EUSINE_CIANWOOD, CianwoodCity_Text_EusineDefeat
	playbgm MUS_ENCOUNTER_JOHTO_RIVAL, 0
	msgbox CianwoodCity_Text_EusineAfter
	closemessage
	applymovement LOCALID_CIANWOOD_CITY_EUSINE, CianwoodCity_Movement_EusineDepart
	waitmovement 0
	removeobject LOCALID_CIANWOOD_CITY_EUSINE
	setflag FLAG_HIDE_CIANWOOD_CITY_EUSINE
	fadedefaultbgm
	releaseall
	end

CianwoodCity_EventScript_SuicuneGoneAgain::
	setvar VAR_MAP_SCENE_CIANWOOD_CITY, 1
	releaseall
	end

CianwoodCity_Movement_SuicuneApproach::
	jump_2_down
	jump_2_down
	jump_2_right
	step_end

CianwoodCity_Movement_SuicuneDepart::
	jump_2_right
	jump_2_up
	jump_2_right
	jump_2_right
	step_end

CianwoodCity_Movement_EusineApproach::
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

CianwoodCity_Movement_EusineDepart::
	walk_down
	walk_down
	walk_down
	walk_down
	step_end
