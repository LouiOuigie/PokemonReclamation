SlowpokeWell_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SlowpokeWell_B1F_OnFrame
	.byte 0

@ Gold meets the player at the foot of the entrance on their first visit.
SlowpokeWell_B1F_OnFrame::
	map_script_2 VAR_MAP_SCENE_SLOWPOKE_WELL_B1F, 0, SlowpokeWell_B1F_EventScript_GoldAtEntrance
	.2byte 0

SlowpokeWell_B1F_EventScript_Grunt1::
	trainerbattle_single TRAINER_ROCKET_GRUNT_SLOWPOKE_WELL_1, SlowpokeWell_B1F_Text_Grunt1Intro, SlowpokeWell_B1F_Text_Grunt1Defeat
	msgbox SlowpokeWell_B1F_Text_Grunt1PostBattle, MSGBOX_AUTOCLOSE
	end

SlowpokeWell_B1F_EventScript_Grunt2::
	trainerbattle_single TRAINER_ROCKET_GRUNT_SLOWPOKE_WELL_2, SlowpokeWell_B1F_Text_Grunt2Intro, SlowpokeWell_B1F_Text_Grunt2Defeat
	msgbox SlowpokeWell_B1F_Text_Grunt2PostBattle, MSGBOX_AUTOCLOSE
	end

SlowpokeWell_B1F_EventScript_Grunt3::
	trainerbattle_single TRAINER_ROCKET_GRUNT_SLOWPOKE_WELL_3, SlowpokeWell_B1F_Text_Grunt3Intro, SlowpokeWell_B1F_Text_Grunt3Defeat
	msgbox SlowpokeWell_B1F_Text_Grunt3PostBattle, MSGBOX_AUTOCLOSE
	end

@ ---- Story ----
SlowpokeWell_B1F_EventScript_Kurt::
	msgbox SlowpokeWell_B1F_Text_KurtFell, MSGBOX_NPC
	end

SlowpokeWell_B1F_EventScript_Slowpoke1::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_SLOWPOKE, CRY_MODE_NORMAL
	msgbox SlowpokeWell_B1F_Text_SlowpokeNoTail
	waitmoncry
	release
	end

SlowpokeWell_B1F_EventScript_Slowpoke2::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_SLOWPOKE, CRY_MODE_NORMAL
	msgbox SlowpokeWell_B1F_Text_SlowpokeUnaware
	waitmoncry
	release
	end

@ Gold went down first and was beaten by Max. He walks over from (22, 16)
@ to stand beside the player at the entrance mat (20, 19), warns them about
@ Max's Pokémon (the Stolen Party's lead), and leaves for the Pokémon Center.
SlowpokeWell_B1F_EventScript_GoldAtEntrance::
	lockall
	applymovement LOCALID_SLOWPOKE_WELL_GOLD, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_SLOWPOKE_WELL_GOLD, SlowpokeWell_B1F_Movement_GoldToPlayer
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	special BufferStolenPartyLead
	textcolor NPC_TEXT_COLOR_MALE
	msgbox SlowpokeWell_B1F_Text_GoldWarning
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_SLOWPOKE_WELL_GOLD
	setflag FLAG_HIDE_SLOWPOKE_WELL_GOLD
	playse SE_EXIT
	waitse
	fadescreen FADE_FROM_BLACK
	setvar VAR_MAP_SCENE_SLOWPOKE_WELL_B1F, 1
	releaseall
	end

SlowpokeWell_B1F_Movement_GoldToPlayer::
	walk_left
	walk_down
	walk_down
	walk_down
	walk_in_place_faster_left
	step_end

SlowpokeWell_B1F_EventScript_Gold::
	end

@ Executive Max, the first time the player meets him in Johto. He battles
@ with the Stolen Party at full strength (see TrainerUsesStolenParty), so the
@ player is expected to lose; losing costs nothing. He mocks them and pulls
@ Team Rocket out, and the player wakes up healed in Azalea's Pokémon Center.
@ If the player somehow wins, the Rockets leave all the same.
SlowpokeWell_B1F_EventScript_Max::
	lock
	faceplayer
	playbgm MUS_ENCOUNTER_ROCKET, 0
	special BufferStolenPartyLead
	msgbox SlowpokeWell_B1F_Text_MaxIntro
	closemessage
	trainerbattle_earlyrival TRAINER_EXECUTIVE_MAX_SLOWPOKE_WELL, RIVAL_BATTLE_HEAL_AFTER, SlowpokeWell_B1F_Text_MaxDefeat, SlowpokeWell_B1F_Text_MaxVictory
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, SlowpokeWell_B1F_EventScript_MaxBeaten
	msgbox SlowpokeWell_B1F_Text_MaxMocks
	closemessage
	fadescreen FADE_TO_BLACK
	call SlowpokeWell_B1F_EventScript_WellCleared
	setvar VAR_MAP_SCENE_AZALEA_TOWN, 2
	warp MAP_AZALEA_TOWN_POKEMON_CENTER_1F, 7, 4
	waitstate
	release
	end

SlowpokeWell_B1F_EventScript_MaxBeaten::
	setflag FLAG_BEAT_MAX_IN_SLOWPOKE_WELL
	msgbox SlowpokeWell_B1F_Text_MaxRetreats
	closemessage
	fadescreen FADE_TO_BLACK
	call SlowpokeWell_B1F_EventScript_WellCleared
	removeobject LOCALID_SLOWPOKE_WELL_MAX
	removeobject LOCALID_SLOWPOKE_WELL_GRUNT1
	removeobject LOCALID_SLOWPOKE_WELL_GRUNT2
	removeobject LOCALID_SLOWPOKE_WELL_GRUNT3
	removeobject LOCALID_SLOWPOKE_WELL_KURT
	fadescreen FADE_FROM_BLACK
	fadedefaultbgm
	release
	end

@ Everything that changes once Team Rocket leaves the well.
SlowpokeWell_B1F_EventScript_WellCleared::
	setflag FLAG_HIDE_SLOWPOKE_WELL_ROCKETS
	setflag FLAG_HIDE_SLOWPOKE_WELL_KURT
	setflag FLAG_HIDE_SLOWPOKE_WELL_GOLD
	setflag FLAG_HIDE_AZALEA_TOWN_WELL_GUARD
	setflag FLAG_HIDE_AZALEA_TOWN_ROCKETS
	clearflag FLAG_HIDE_KURTS_HOUSE_KURT
	clearflag FLAG_HIDE_KURTS_HOUSE_SLOWPOKE
	setvar VAR_MAP_SCENE_AZALEA_TOWN, 3
	return
