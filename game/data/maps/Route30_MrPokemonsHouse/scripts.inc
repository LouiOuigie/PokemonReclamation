Route30_MrPokemonsHouse_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Route30_MrPokemonsHouse_OnFrame
	.byte 0

@ Runs when the player arrives on Elm's errand (lab scene 3).
Route30_MrPokemonsHouse_OnFrame::
	map_script_2 VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 3, Route30_MrPokemonsHouse_EventScript_Errand
	.2byte 0

Route30_MrPokemonsHouse_EventScript_MrPokemon::
	msgbox Route30_MrPokemonsHouse_Text_MrPokemonAfter, MSGBOX_NPC
	end

@ Mr. Pokemon hands over the Mystery Egg and heals the party. Then Elm phones:
@ Silver has stolen the last Johto starter. That starter's ball leaves the lab
@ table, Silver leaves New Bark Town and lies in wait in Cherrygrove City, and
@ the officer appears in the lab.
Route30_MrPokemonsHouse_EventScript_Errand::
	lockall
	applymovement LOCALID_PLAYER, Route30_MrPokemonsHouse_Movement_PlayerToMrPokemon
	waitmovement 0
	textcolor NPC_TEXT_COLOR_MALE
	msgbox Route30_MrPokemonsHouse_Text_MrPokemonIntro
	textcolor NPC_TEXT_COLOR_NEUTRAL
	message Route30_MrPokemonsHouse_Text_ReceivedMysteryEgg
	waitmessage
	playfanfare MUS_OBTAIN_KEY_ITEM
	waitfanfare
	setflag FLAG_GOT_MYSTERY_EGG
	textcolor NPC_TEXT_COLOR_MALE
	msgbox Route30_MrPokemonsHouse_Text_MrPokemonRest
	closemessage
	call EventScript_OutOfCenterPartyHeal
	msgbox Route30_MrPokemonsHouse_Text_MrPokemonGoodbye
	closemessage
	delay 30
	playse SE_PC_ON
	waitse
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox Route30_MrPokemonsHouse_Text_PhoneRinging
	textcolor NPC_TEXT_COLOR_MALE
	msgbox Route30_MrPokemonsHouse_Text_ElmOnThePhone
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox Route30_MrPokemonsHouse_Text_PhoneClick
	call_if_eq VAR_JOHTO_STARTER, 0, Route30_MrPokemonsHouse_EventScript_SilverTookChikorita
	call_if_eq VAR_JOHTO_STARTER, 1, Route30_MrPokemonsHouse_EventScript_SilverTookCyndaquil
	call_if_eq VAR_JOHTO_STARTER, 2, Route30_MrPokemonsHouse_EventScript_SilverTookTotodile
	setflag FLAG_HIDE_NEW_BARK_TOWN_SILVER
	clearflag FLAG_HIDE_ELMS_LAB_OFFICER
	setvar VAR_MAP_SCENE_CHERRYGROVE_CITY, 1
	@ The lab scene starts at the door. A blackout would put us beside Elm instead.
	setrespawn HEAL_LOCATION_CHERRYGROVE_CITY
	setvar VAR_MAP_SCENE_NEW_BARK_TOWN_ELMS_LAB, 4
	releaseall
	end

Route30_MrPokemonsHouse_EventScript_SilverTookChikorita::
	setflag FLAG_HIDE_ELMS_LAB_CHIKORITA_BALL
	return

Route30_MrPokemonsHouse_EventScript_SilverTookCyndaquil::
	setflag FLAG_HIDE_ELMS_LAB_CYNDAQUIL_BALL
	return

Route30_MrPokemonsHouse_EventScript_SilverTookTotodile::
	setflag FLAG_HIDE_ELMS_LAB_TOTODILE_BALL
	return

@ From the door mat at (4, 8) to (4, 5), in front of Mr. Pokemon
Route30_MrPokemonsHouse_Movement_PlayerToMrPokemon::
	walk_up
	walk_up
	walk_up
	step_end

Route30_MrPokemonsHouse_EventScript_ForeignMagazines::
	msgbox Route30_MrPokemonsHouse_Text_ForeignMagazines, MSGBOX_SIGN
	end

Route30_MrPokemonsHouse_EventScript_BrokenComputer::
	msgbox Route30_MrPokemonsHouse_Text_BrokenComputer, MSGBOX_SIGN
	end

Route30_MrPokemonsHouse_EventScript_StrangeCoins::
	msgbox Route30_MrPokemonsHouse_Text_StrangeCoins, MSGBOX_SIGN
	end
