@ Pokémon Reclamation, the Masters League (docs/masters-league-plan.md): what its cities and GYMs share.

@ Called when a Leader falls for the first time, with VAR_0x8004 the city (MASTERS_PLACE_*).
@ The second to fall brings GOLD to that GYM's door; unbeaten, he moves on to the next Leader's.
MastersLeague_EventScript_LeaderFell::
	goto_if_defeated TRAINER_GOLD_MASTERS_TOTODILE, EventScript_Return
	goto_if_defeated TRAINER_GOLD_MASTERS_CHIKORITA, EventScript_Return
	goto_if_defeated TRAINER_GOLD_MASTERS_CYNDAQUIL, EventScript_Return
	specialvar VAR_RESULT, CountBeatenMastersLeaders
	goto_if_lt VAR_RESULT, 2, EventScript_Return
	copyvar VAR_MASTERS_RIVAL_PLACE, VAR_0x8004
	return

@ VAR_TEMP_3: GOLD's object in this city.
MastersLeague_EventScript_GoldMeetsPlayer::
	lockall
	textcolor NPC_TEXT_COLOR_MALE
	setvar VAR_TEMP_2, 2
	playse SE_PIN
	applymovement VAR_TEMP_3, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	applymovement VAR_TEMP_3, MastersLeague_Movement_GoldToPlayer
	waitmovement 0
	msgbox MastersLeague_Text_GoldIntro
	goto MastersLeague_EventScript_GoldBattle

@ Only after losing to him, or coming back to him by another way.
MastersLeague_EventScript_GoldTalk::
	lock
	faceplayer
	copyvar VAR_TEMP_3, VAR_LAST_TALKED
	msgbox MastersLeague_Text_GoldWaited
	goto MastersLeague_EventScript_GoldBattle

MastersLeague_EventScript_GoldBattle::
	closemessage
	call EventScript_OutOfCenterPartyHeal
	msgbox MastersLeague_Text_GoldReady
	call_if_eq VAR_JOHTO_STARTER, 0, MastersLeague_EventScript_GoldTotodile
	call_if_eq VAR_JOHTO_STARTER, 1, MastersLeague_EventScript_GoldChikorita
	call_if_eq VAR_JOHTO_STARTER, 2, MastersLeague_EventScript_GoldCyndaquil
	setvar VAR_MASTERS_RIVAL_PLACE, 0
	msgbox MastersLeague_Text_GoldAfter
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject VAR_TEMP_3
	fadescreen FADE_FROM_BLACK
	releaseall
	end

MastersLeague_EventScript_GoldTotodile::
	trainerbattle_no_intro TRAINER_GOLD_MASTERS_TOTODILE, MastersLeague_Text_GoldDefeat
	return

MastersLeague_EventScript_GoldChikorita::
	trainerbattle_no_intro TRAINER_GOLD_MASTERS_CHIKORITA, MastersLeague_Text_GoldDefeat
	return

MastersLeague_EventScript_GoldCyndaquil::
	trainerbattle_no_intro TRAINER_GOLD_MASTERS_CYNDAQUIL, MastersLeague_Text_GoldDefeat
	return

MastersLeague_Movement_GoldToPlayer::
	walk_right
	walk_right
	walk_right
	step_end

MastersLeague_Text_GoldIntro::
    .string "GOLD: {PLAYER}! Another LEADER\n"
    .string "down? I knew I'd catch you here.\p"
    .string "Since the summit I've trained day\n"
    .string "and night, {PLAYER}. And I kept\l"
    .string "thinking about our last battle.\p"
    .string "Here, I'll patch up your team.\n"
    .string "No excuses for either of us!$"

MastersLeague_Text_GoldWaited::
    .string "GOLD: There you are, {PLAYER}! You\n"
    .string "didn't think I'd left, did you?\p"
    .string "Here, I'll patch up your team.\n"
    .string "Then we battle!$"

MastersLeague_Text_GoldReady::
    .string "GOLD: You know these POKéMON from\n"
    .string "VICTORY ROAD. But you don't know\l"
    .string "what they can do now!$"

MastersLeague_Text_GoldDefeat::
    .string "We were so close this time…$"

MastersLeague_Text_GoldAfter::
    .string "GOLD: You've grown again. How do\n"
    .string "you keep doing that?\p"
    .string "I'll have to train harder. I have\n"
    .string "a place in mind, too. Somewhere\l"
    .string "you'll have to pass.\p"
    .string "Don't lose to anyone before then,\n"
    .string "{PLAYER}!$"

@ Gives VAR_TEMP_1 (species) at level 30, to the party or a box. VAR_TEMP_2: FALSE if there was no room at all.
MastersLeague_EventScript_GivePrizeMon::
	givemon VAR_TEMP_1, 30
	copyvar VAR_TEMP_2, VAR_RESULT  @ 0 party, 1 box, 2 no room; the nickname question changes VAR_RESULT
	goto_if_eq VAR_TEMP_2, 2, MastersLeague_EventScript_NoRoomForPrizeMon
	bufferspeciesname STR_VAR_1, VAR_TEMP_1
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message Text_PlayerObtainedTheMon
	waitmessage
	waitfanfare
	msgbox Text_GiveNicknameToThisMon, MSGBOX_YESNO
	goto_if_eq VAR_TEMP_2, 1, MastersLeague_EventScript_PrizeMonInBox
	call_if_eq VAR_RESULT, YES, MastersLeague_EventScript_NamePartyPrizeMon
	goto MastersLeague_EventScript_GavePrizeMon

MastersLeague_EventScript_NamePartyPrizeMon::
	call EventScript_GetGiftMonPartySlot
	call EventScript_ChangePokemonNickname
	return

MastersLeague_EventScript_PrizeMonInBox::
	call_if_eq VAR_RESULT, YES, EventScript_NameReceivedBoxMon
	call EventScript_TransferredToPC
MastersLeague_EventScript_GavePrizeMon::
	call EventScript_RestorePrevTextColor
	setvar VAR_TEMP_2, TRUE
	return

MastersLeague_EventScript_NoRoomForPrizeMon::
	textcolor NPC_TEXT_COLOR_NEUTRAL
	msgbox Text_NoMoreRoomForPokemon
	call EventScript_RestorePrevTextColor
	setvar VAR_TEMP_2, FALSE
	return

@ HOENN's ELITE FOUR and STEVEN. Each of the four, beaten, says where the next one is; the last one, where STEVEN is.
MastersLeague_EventScript_HoennWhoIsNext::
	goto_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY_MASTERS, MastersLeague_EventScript_SidneyIsNext
	goto_if_not_defeated TRAINER_ELITE_FOUR_PHOEBE_MASTERS, MastersLeague_EventScript_PhoebeIsNext
	goto_if_not_defeated TRAINER_ELITE_FOUR_GLACIA_MASTERS, MastersLeague_EventScript_GlaciaIsNext
	goto_if_not_defeated TRAINER_ELITE_FOUR_DRAKE_MASTERS, MastersLeague_EventScript_DrakeIsNext
	goto_if_not_defeated TRAINER_CHAMPION_STEVEN_MASTERS, MastersLeague_EventScript_StevenIsNext
	release
	end

MastersLeague_EventScript_SidneyIsNext::
	msgbox MastersLeague_Text_SidneyIsNext
	release
	end

MastersLeague_EventScript_PhoebeIsNext::
	msgbox MastersLeague_Text_PhoebeIsNext
	release
	end

MastersLeague_EventScript_GlaciaIsNext::
	msgbox MastersLeague_Text_GlaciaIsNext
	release
	end

MastersLeague_EventScript_DrakeIsNext::
	msgbox MastersLeague_Text_DrakeIsNext
	release
	end

MastersLeague_EventScript_StevenIsNext::
	msgbox MastersLeague_Text_StevenIsNext
	release
	end

MastersLeague_Text_SidneyIsNext::
    .string "SIDNEY said he'd wait in the DARK\n"
    .string "CAVE, on the side near BLACKTHORN\l"
    .string "CITY.$"

MastersLeague_Text_PhoebeIsNext::
    .string "PHOEBE went to LAVENDER TOWN.\n"
    .string "She'll be at the very top of the\l"
    .string "POKéMON TOWER.$"

MastersLeague_Text_GlaciaIsNext::
    .string "GLACIA is in JOHTO's ICE PATH, past\n"
    .string "the great sheet of ice on the side\l"
    .string "near MAHOGANY TOWN.$"

MastersLeague_Text_DrakeIsNext::
    .string "DRAKE set off for the DRAGON'S DEN\n"
    .string "in BLACKTHORN CITY.$"

MastersLeague_Text_StevenIsNext::
    .string "You've beaten all four of us!\n"
    .string "There's someone else who came with\l"
    .string "us.\p"
    .string "STEVEN, who was our CHAMPION, is\n"
    .string "deep in MT. MOON, by the place\l"
    .string "where they dig up fossils.$"
