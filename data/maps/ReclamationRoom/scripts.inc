@ A stand-in room for testing the Reclamation (DEBUG_START_AT_RECLAMATION): the
@ final fight with Executive Max and the Stolen Party, before the real place
@ for it exists. The ladder leads to Mahogany Town.
ReclamationRoom_MapScripts::
	.byte 0

@ Max fights with the Stolen Party (TrainerUsesStolenParty), the ace last. A
@ loss costs nothing: the party is healed and Max waits. A win brings the
@ party back to the PC, the bag and the money back, and opens the sealed boxes
@ (TheftReturnEverything). The refusals (#29) are not built yet.
ReclamationRoom_EventScript_Max::
	lock
	faceplayer
	playbgm MUS_ENCOUNTER_ROCKET, 0
	msgbox ReclamationRoom_Text_MaxIntro
	closemessage
	trainerbattle_earlyrival TRAINER_EXECUTIVE_MAX_RECLAMATION, RIVAL_BATTLE_HEAL_AFTER, ReclamationRoom_Text_MaxDefeat, ReclamationRoom_Text_MaxVictory
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, ReclamationRoom_EventScript_MaxBeaten
	msgbox ReclamationRoom_Text_MaxAgain
	release
	end

ReclamationRoom_EventScript_MaxBeaten::
	msgbox ReclamationRoom_Text_MaxGivesUp
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_RECLAMATION_MAX
	setflag FLAG_HIDE_RECLAMATION_MAX
	fadescreen FADE_FROM_BLACK
	special TheftReturnEverything
	playfanfare MUS_OBTAIN_KEY_ITEM
	msgbox ReclamationRoom_Text_TeamBack
	waitfanfare
	msgbox ReclamationRoom_Text_SentToPC
	fadedefaultbgm
	release
	end
