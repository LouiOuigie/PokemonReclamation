RuinsOfAlph_ResearchCenter_MapScripts::
	.byte 0

@ RuinsOfAlph_ResearchCenter_EventScript_Scientist1/2/3 are story scripts (not defined here).

RuinsOfAlph_ResearchCenter_EventScript_Computer::
	msgbox RuinsOfAlph_ResearchCenter_Text_ExplorationYear10, MSGBOX_SIGN
	end

RuinsOfAlph_ResearchCenter_EventScript_Printer::
	msgbox RuinsOfAlph_ResearchCenter_Text_DoesntWorkYet, MSGBOX_SIGN
	end

RuinsOfAlph_ResearchCenter_EventScript_Bookshelf::
	msgbox RuinsOfAlph_ResearchCenter_Text_AcademicBooks, MSGBOX_SIGN
	end

@ Pokémon Reclamation: Crystal's scientists. There is no Unown Dex here, so "Unown
@ appeared" means any puzzle is solved and "all Unown" means all four are.
RuinsOfAlph_ResearchCenter_EventScript_CheckPuzzles::
	setvar VAR_RESULT, 0
	call_if_set FLAG_SOLVED_KABUTO_PUZZLE, RuinsOfAlph_ResearchCenter_EventScript_AddPuzzle
	call_if_set FLAG_SOLVED_OMANYTE_PUZZLE, RuinsOfAlph_ResearchCenter_EventScript_AddPuzzle
	call_if_set FLAG_SOLVED_AERODACTYL_PUZZLE, RuinsOfAlph_ResearchCenter_EventScript_AddPuzzle
	call_if_set FLAG_SOLVED_HO_OH_PUZZLE, RuinsOfAlph_ResearchCenter_EventScript_AddPuzzle
	return

RuinsOfAlph_ResearchCenter_EventScript_AddPuzzle::
	addvar VAR_RESULT, 1
	return

RuinsOfAlph_ResearchCenter_EventScript_Scientist1::
	lock
	faceplayer
	call RuinsOfAlph_ResearchCenter_EventScript_CheckPuzzles
	goto_if_eq VAR_RESULT, 4, RuinsOfAlph_ResearchCenter_EventScript_Scientist1All
	goto_if_ne VAR_RESULT, 0, RuinsOfAlph_ResearchCenter_EventScript_Scientist1Appeared
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist1
	release
	end

RuinsOfAlph_ResearchCenter_EventScript_Scientist1Appeared::
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist1Appeared
	release
	end

RuinsOfAlph_ResearchCenter_EventScript_Scientist1All::
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist1All
	release
	end

RuinsOfAlph_ResearchCenter_EventScript_Scientist2::
	lock
	faceplayer
	call RuinsOfAlph_ResearchCenter_EventScript_CheckPuzzles
	goto_if_eq VAR_RESULT, 4, RuinsOfAlph_ResearchCenter_EventScript_Scientist2All
	goto_if_ne VAR_RESULT, 0, RuinsOfAlph_ResearchCenter_EventScript_Scientist2Appeared
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist2
	release
	end

RuinsOfAlph_ResearchCenter_EventScript_Scientist2Appeared::
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist2Appeared
	release
	end

RuinsOfAlph_ResearchCenter_EventScript_Scientist2All::
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist2All
	release
	end

@ Pokémon Reclamation: the Unown-dex prize (the project owner's request). He counts the
@ UNOWN letters caught (special CountCaughtUnown) and gives a BELDUM for all 26.
RuinsOfAlph_ResearchCenter_EventScript_Scientist3::
	lock
	faceplayer
	goto_if_set FLAG_GOT_UNOWN_PRIZE, RuinsOfAlph_ResearchCenter_EventScript_Scientist3After
	specialvar VAR_RESULT, CountCaughtUnown
	goto_if_eq VAR_RESULT, 26, RuinsOfAlph_ResearchCenter_EventScript_Scientist3Prize
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist3
	release
	end

RuinsOfAlph_ResearchCenter_EventScript_Scientist3Prize::
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist3AllCaught
	getpartysize
	goto_if_eq VAR_RESULT, PARTY_SIZE, RuinsOfAlph_ResearchCenter_EventScript_Scientist3PartyFull
	givemon SPECIES_BELDUM, 20
	setflag FLAG_GOT_UNOWN_PRIZE
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message RuinsOfAlph_ResearchCenter_Text_ReceivedBeldum
	waitmessage
	waitfanfare
	waitbuttonpress
	textcolor NPC_TEXT_COLOR_MALE
RuinsOfAlph_ResearchCenter_EventScript_Scientist3After::
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist3After
	release
	end

RuinsOfAlph_ResearchCenter_EventScript_Scientist3PartyFull::
	msgbox RuinsOfAlph_ResearchCenter_Text_Scientist3PartyFull
	release
	end
