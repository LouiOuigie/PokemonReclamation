MtSilver_3F_MapScripts::
	.byte 0

@ SILVER comes down the corridor to the player. It is two cells wide, so he blocks nothing afterwards.
MtSilver_3F_EventScript_SilverLeft::
	lockall
	call MtSilver_3F_EventScript_SilverSeesPlayer
	applymovement LOCALID_MT_SILVER_SILVER, MtSilver_3F_Movement_SilverDown
	waitmovement 0
	goto MtSilver_3F_EventScript_SilverBattle

MtSilver_3F_EventScript_SilverRight::
	lockall
	call MtSilver_3F_EventScript_SilverSeesPlayer
	applymovement LOCALID_MT_SILVER_SILVER, MtSilver_3F_Movement_SilverRightDown
	waitmovement 0
MtSilver_3F_EventScript_SilverBattle::
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox MtSilver_3F_Text_SilverIntro
	call_if_eq VAR_JOHTO_STARTER, 0, MtSilver_3F_EventScript_SilverSwampert
	call_if_eq VAR_JOHTO_STARTER, 1, MtSilver_3F_EventScript_SilverSceptile
	call_if_eq VAR_JOHTO_STARTER, 2, MtSilver_3F_EventScript_SilverBlaziken
	setvar VAR_MAP_SCENE_MT_SILVER, 3
	copyobjectxytoperm LOCALID_MT_SILVER_SILVER
	msgbox MtSilver_3F_Text_SilverAfter
	closemessage
	call EventScript_OutOfCenterPartyHeal
	msgbox MtSilver_3F_Text_SilverLater
	releaseall
	end

MtSilver_3F_EventScript_SilverSeesPlayer::
	textcolor NPC_TEXT_COLOR_MALE
	playse SE_PIN
	applymovement LOCALID_MT_SILVER_SILVER, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_MT_SILVER_SILVER, Common_Movement_Delay48
	waitmovement 0
	return

MtSilver_3F_EventScript_SilverSwampert::
	trainerbattle_no_intro TRAINER_SILVER_MT_SILVER_SWAMPERT, MtSilver_3F_Text_SilverDefeat
	return

MtSilver_3F_EventScript_SilverSceptile::
	trainerbattle_no_intro TRAINER_SILVER_MT_SILVER_SCEPTILE, MtSilver_3F_Text_SilverDefeat
	return

MtSilver_3F_EventScript_SilverBlaziken::
	trainerbattle_no_intro TRAINER_SILVER_MT_SILVER_BLAZIKEN, MtSilver_3F_Text_SilverDefeat
	return

@ Beaten once, he battles again as often as asked: five levels higher once BLUE is beaten (StrengthenMastersLeagueParty).
MtSilver_3F_EventScript_Silver::
	lock
	faceplayer
	call_if_lt VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_3F_EventScript_SilverAsksFirst
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_3F_EventScript_SilverAsks
	goto_if_eq VAR_RESULT, NO, MtSilver_3F_EventScript_SilverNotNow
	msgbox MtSilver_3F_Text_SilverAgainYes
	call_if_eq VAR_JOHTO_STARTER, 0, MtSilver_3F_EventScript_SilverSwampert
	call_if_eq VAR_JOHTO_STARTER, 1, MtSilver_3F_EventScript_SilverSceptile
	call_if_eq VAR_JOHTO_STARTER, 2, MtSilver_3F_EventScript_SilverBlaziken
	msgbox MtSilver_3F_Text_SilverAgainAfter
	release
	end

MtSilver_3F_EventScript_SilverAsksFirst::
	msgbox MtSilver_3F_Text_SilverAgainFirst, MSGBOX_YESNO
	return

MtSilver_3F_EventScript_SilverAsks::
	msgbox MtSilver_3F_Text_SilverAgain, MSGBOX_YESNO
	return

MtSilver_3F_EventScript_SilverNotNow::
	call_if_lt VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_3F_EventScript_SilverSaysGoOn
	call_if_ge VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_3F_EventScript_SilverSaysNotNow
	release
	end

MtSilver_3F_EventScript_SilverSaysGoOn::
	msgbox MtSilver_3F_Text_SilverLater
	return

MtSilver_3F_EventScript_SilverSaysNotNow::
	msgbox MtSilver_3F_Text_SilverNotNow
	return

MtSilver_3F_Movement_SilverRightDown::
	walk_right
MtSilver_3F_Movement_SilverDown::
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

@ BLUE, the last battle of the game. He looks out from the summit until the player speaks. The first win
@ leads to the HALL OF FAME (VAR_MASTERS_LEAGUE 5) and the credits; after that he battles for fun.
MtSilver_3F_EventScript_Blue::
	lock
	goto_if_ge VAR_MAP_SCENE_MT_SILVER, 4, MtSilver_3F_EventScript_BlueAgain
	fadeoutbgm 4
	msgbox MtSilver_3F_Text_BlueBack
	closemessage
	delay 40
	faceplayer
	delay 20
	msgbox MtSilver_3F_Text_BlueIntro
	savebgm MUS_NONE  @ no music when the battle is over either; the next map clears this
	call_if_eq VAR_STARTER_MON, 0, MtSilver_3F_EventScript_BlueBulbasaur
	call_if_eq VAR_STARTER_MON, 1, MtSilver_3F_EventScript_BlueSquirtle
	call_if_eq VAR_STARTER_MON, 2, MtSilver_3F_EventScript_BlueCharmander
	setvar VAR_MAP_SCENE_MT_SILVER, 4
	msgbox MtSilver_3F_Text_BlueAfter
	call MtSilver_3F_EventScript_BlueTicket
	msgbox MtSilver_3F_Text_BlueGo
	closemessage
	setvar VAR_MASTERS_LEAGUE, 5
	warp MAP_POKEMON_LEAGUE_HALL_OF_FAME, 5, 12
	waitstate
	release
	end

@ Games that won the LEAGUE in an earlier version have a ticket already.
MtSilver_3F_EventScript_BlueTicket::
	setflag FLAG_ENABLE_SHIP_BIRTH_ISLAND
	setflag FLAG_RECEIVED_AURORA_TICKET
	checkitem ITEM_AURORA_TICKET
	goto_if_eq VAR_RESULT, TRUE, MtSilver_3F_EventScript_BlueHasTicket
	checkitemspace ITEM_AURORA_TICKET
	goto_if_eq VAR_RESULT, FALSE, MtSilver_3F_EventScript_BlueNoRoom
	msgbox MtSilver_3F_Text_BlueTicket
	giveitem_msg MtSilver_3F_Text_ReceivedTicket, ITEM_AURORA_TICKET, 1, MUS_OBTAIN_KEY_ITEM
	msgbox MtSilver_3F_Text_BlueExplainsTicket
	return

MtSilver_3F_EventScript_BlueHasTicket::
	msgbox MtSilver_3F_Text_BlueHasTicket
	return

MtSilver_3F_EventScript_BlueNoRoom::
	msgbox MtSilver_3F_Text_BlueNoRoom
	return

MtSilver_3F_EventScript_BlueAgain::
	faceplayer
	checkitem ITEM_AURORA_TICKET
	call_if_eq VAR_RESULT, FALSE, MtSilver_3F_EventScript_BlueTicket
	msgbox MtSilver_3F_Text_BlueAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtSilver_3F_EventScript_BlueNotNow
	msgbox MtSilver_3F_Text_BlueAgainYes
	call_if_eq VAR_STARTER_MON, 0, MtSilver_3F_EventScript_BlueBulbasaur
	call_if_eq VAR_STARTER_MON, 1, MtSilver_3F_EventScript_BlueSquirtle
	call_if_eq VAR_STARTER_MON, 2, MtSilver_3F_EventScript_BlueCharmander
	msgbox MtSilver_3F_Text_BlueAgainAfter
	release
	end

MtSilver_3F_EventScript_BlueNotNow::
	msgbox MtSilver_3F_Text_BlueNotNow
	release
	end

MtSilver_3F_EventScript_BlueBulbasaur::
	trainerbattle_no_intro TRAINER_BLUE_MT_SILVER_BULBASAUR, MtSilver_3F_Text_BlueDefeat
	return

MtSilver_3F_EventScript_BlueSquirtle::
	trainerbattle_no_intro TRAINER_BLUE_MT_SILVER_SQUIRTLE, MtSilver_3F_Text_BlueDefeat
	return

MtSilver_3F_EventScript_BlueCharmander::
	trainerbattle_no_intro TRAINER_BLUE_MT_SILVER_CHARMANDER, MtSilver_3F_Text_BlueDefeat
	return
