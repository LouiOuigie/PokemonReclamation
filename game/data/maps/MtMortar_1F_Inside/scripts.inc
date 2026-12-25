MtMortar_1F_Inside_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MtMortar_1F_Inside_OnTransition
	.byte 0

MtMortar_1F_Inside_OnTransition::
	call_if_set FLAG_MOVED_MT_MORTAR_BOULDER, MtMortar_1F_Inside_EventScript_BoulderAside
	end

MtMortar_1F_Inside_EventScript_BoulderAside::
	setobjectxyperm LOCALID_MT_MORTAR_BOULDER, 23, 43
	return

@ Crystal's STRENGTH boulder. Here KIYO's follower HANK shoves it aside, so the hall is open right
@ after MORTY (HM04 is only in Olivine); STRENGTH doesn't move it.
MtMortar_1F_Inside_EventScript_Boulder::
	msgbox MtMortar_1F_Inside_Text_Boulder, MSGBOX_SIGN
	end

@ HANK battles once the three followers in the front caves are beaten, then pushes the boulder.
MtMortar_1F_Inside_EventScript_Hank::
	lock
	faceplayer
	goto_if_set FLAG_MOVED_MT_MORTAR_BOULDER, MtMortar_1F_Inside_EventScript_HankAfter
	goto_if_defeated TRAINER_BLACK_BELT_HANK, MtMortar_1F_Inside_EventScript_HankPush
	setvar VAR_0x8004, 0
	call_if_not_defeated TRAINER_BLACK_BELT_GORO, MtMortar_1F_Inside_EventScript_CountOne
	call_if_not_defeated TRAINER_BLACK_BELT_DAIKI, MtMortar_1F_Inside_EventScript_CountOne
	call_if_not_defeated TRAINER_CRUSH_GIRL_MIKA, MtMortar_1F_Inside_EventScript_CountOne
	goto_if_ne VAR_0x8004, 0, MtMortar_1F_Inside_EventScript_HankNotYet
	msgbox MtMortar_1F_Inside_Text_HankIntro
	trainerbattle_no_intro TRAINER_BLACK_BELT_HANK, MtMortar_1F_Inside_Text_HankDefeat
MtMortar_1F_Inside_EventScript_HankPush::
	msgbox MtMortar_1F_Inside_Text_HankPush
	closemessage
	playse SE_M_STRENGTH
	applymovement LOCALID_MT_MORTAR_BOULDER, MtMortar_1F_Inside_Movement_Push
	applymovement LOCALID_MT_MORTAR_HANK, MtMortar_1F_Inside_Movement_Push
	waitmovement 0
	applymovement LOCALID_MT_MORTAR_HANK, MtMortar_1F_Inside_Movement_HankBack
	waitmovement 0
	copyobjectxytoperm LOCALID_MT_MORTAR_BOULDER
	setflag FLAG_MOVED_MT_MORTAR_BOULDER
MtMortar_1F_Inside_EventScript_HankAfter::
	goto_if_not_defeated TRAINER_BLACK_BELT_HANK, MtMortar_1F_Inside_EventScript_HankAgain
	msgbox MtMortar_1F_Inside_Text_HankAfter
	release
	end

@ Since the Masters League's summit he and KIYO want another battle, as all of JOHTO does.
MtMortar_1F_Inside_EventScript_HankAgain::
	msgbox MtMortar_1F_Inside_Text_HankAgain
	trainerbattle_no_intro TRAINER_BLACK_BELT_HANK, MtMortar_1F_Inside_Text_HankAgainDefeat
	lock
	faceplayer
	msgbox MtMortar_1F_Inside_Text_HankAfter
	release
	end

MtMortar_1F_Inside_EventScript_HankNotYet::
	buffernumberstring STR_VAR_1, VAR_0x8004
	msgbox MtMortar_1F_Inside_Text_HankNotYet
	release
	end

MtMortar_1F_Inside_EventScript_CountOne::
	addvar VAR_0x8004, 1
	return

MtMortar_1F_Inside_Movement_Push::
	walk_slow_right
	walk_slow_right
	step_end

MtMortar_1F_Inside_Movement_HankBack::
	walk_left
	walk_left
	walk_in_place_faster_down
	step_end

@ ---------------------------------------------------------------------------
@ Trainers (docs/mt-mortar-plan.md). MILLER and MARKUS are Crystal's. All have VS Seeker rematches.

MtMortar_1F_Inside_EventScript_Miller::
	trainerbattle_single TRAINER_POKEMANIAC_MILLER, MtMortar_1F_Inside_Text_MillerIntro, MtMortar_1F_Inside_Text_MillerDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_MillerRematch
	msgbox MtMortar_1F_Inside_Text_MillerPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_MillerRematch::
	trainerbattle_rematch TRAINER_POKEMANIAC_MILLER, MtMortar_1F_Inside_Text_MillerIntro, MtMortar_1F_Inside_Text_MillerDefeat
	msgbox MtMortar_1F_Inside_Text_MillerPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Rena::
	trainerbattle_single TRAINER_CRUSH_GIRL_RENA, MtMortar_1F_Inside_Text_RenaIntro, MtMortar_1F_Inside_Text_RenaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_RenaRematch
	msgbox MtMortar_1F_Inside_Text_RenaPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_RenaRematch::
	trainerbattle_rematch TRAINER_CRUSH_GIRL_RENA, MtMortar_1F_Inside_Text_RenaIntro, MtMortar_1F_Inside_Text_RenaDefeat
	msgbox MtMortar_1F_Inside_Text_RenaPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Denzo::
	trainerbattle_single TRAINER_HIKER_DENZO, MtMortar_1F_Inside_Text_DenzoIntro, MtMortar_1F_Inside_Text_DenzoDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_DenzoRematch
	msgbox MtMortar_1F_Inside_Text_DenzoPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_DenzoRematch::
	trainerbattle_rematch TRAINER_HIKER_DENZO, MtMortar_1F_Inside_Text_DenzoIntro, MtMortar_1F_Inside_Text_DenzoDefeat
	msgbox MtMortar_1F_Inside_Text_DenzoPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Takeo::
	trainerbattle_single TRAINER_BLACK_BELT_TAKEO, MtMortar_1F_Inside_Text_TakeoIntro, MtMortar_1F_Inside_Text_TakeoDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_TakeoRematch
	msgbox MtMortar_1F_Inside_Text_TakeoPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_TakeoRematch::
	trainerbattle_rematch TRAINER_BLACK_BELT_TAKEO, MtMortar_1F_Inside_Text_TakeoIntro, MtMortar_1F_Inside_Text_TakeoDefeat
	msgbox MtMortar_1F_Inside_Text_TakeoPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Shin::
	trainerbattle_single TRAINER_COOLTRAINER_SHIN, MtMortar_1F_Inside_Text_ShinIntro, MtMortar_1F_Inside_Text_ShinDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_ShinRematch
	msgbox MtMortar_1F_Inside_Text_ShinPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_ShinRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_SHIN, MtMortar_1F_Inside_Text_ShinIntro, MtMortar_1F_Inside_Text_ShinDefeat
	msgbox MtMortar_1F_Inside_Text_ShinPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Aya::
	trainerbattle_single TRAINER_COOLTRAINER_AYA, MtMortar_1F_Inside_Text_AyaIntro, MtMortar_1F_Inside_Text_AyaDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_AyaRematch
	msgbox MtMortar_1F_Inside_Text_AyaPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_AyaRematch::
	trainerbattle_rematch TRAINER_COOLTRAINER_AYA, MtMortar_1F_Inside_Text_AyaIntro, MtMortar_1F_Inside_Text_AyaDefeat
	msgbox MtMortar_1F_Inside_Text_AyaPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Tomoe::
	trainerbattle_single TRAINER_CRUSH_GIRL_TOMOE, MtMortar_1F_Inside_Text_TomoeIntro, MtMortar_1F_Inside_Text_TomoeDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_TomoeRematch
	msgbox MtMortar_1F_Inside_Text_TomoePostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_TomoeRematch::
	trainerbattle_rematch TRAINER_CRUSH_GIRL_TOMOE, MtMortar_1F_Inside_Text_TomoeIntro, MtMortar_1F_Inside_Text_TomoeDefeat
	msgbox MtMortar_1F_Inside_Text_TomoePostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Benkei::
	trainerbattle_single TRAINER_BLACK_BELT_BENKEI, MtMortar_1F_Inside_Text_BenkeiIntro, MtMortar_1F_Inside_Text_BenkeiDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_BenkeiRematch
	msgbox MtMortar_1F_Inside_Text_BenkeiPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_BenkeiRematch::
	trainerbattle_rematch TRAINER_BLACK_BELT_BENKEI, MtMortar_1F_Inside_Text_BenkeiIntro, MtMortar_1F_Inside_Text_BenkeiDefeat
	msgbox MtMortar_1F_Inside_Text_BenkeiPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_Markus::
	trainerbattle_single TRAINER_SUPER_NERD_MARKUS, MtMortar_1F_Inside_Text_MarkusIntro, MtMortar_1F_Inside_Text_MarkusDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, MtMortar_1F_Inside_EventScript_MarkusRematch
	msgbox MtMortar_1F_Inside_Text_MarkusPostBattle, MSGBOX_AUTOCLOSE
	end

MtMortar_1F_Inside_EventScript_MarkusRematch::
	trainerbattle_rematch TRAINER_SUPER_NERD_MARKUS, MtMortar_1F_Inside_Text_MarkusIntro, MtMortar_1F_Inside_Text_MarkusDefeat
	msgbox MtMortar_1F_Inside_Text_MarkusPostBattle, MSGBOX_AUTOCLOSE
	end

@ KIYO, the KARATE KING: Crystal's battle and gift, from B1F moved up to the hall (TYROGUE 10 there).
MtMortar_1F_Inside_EventScript_Kiyo::
	lock
	faceplayer
	goto_if_set FLAG_GOT_TYROGUE_FROM_KIYO, MtMortar_1F_Inside_EventScript_KiyoAfter
	goto_if_defeated TRAINER_KARATE_KING_KIYO, MtMortar_1F_Inside_EventScript_KiyoReward
	msgbox MtMortar_1F_Inside_Text_KiyoIntro
	trainerbattle_no_intro TRAINER_KARATE_KING_KIYO, MtMortar_1F_Inside_Text_KiyoDefeat
MtMortar_1F_Inside_EventScript_KiyoReward::
	msgbox MtMortar_1F_Inside_Text_KiyoReward
	getpartysize
	goto_if_eq VAR_RESULT, PARTY_SIZE, MtMortar_1F_Inside_EventScript_KiyoPartyFull
	givemon SPECIES_TYROGUE, 25
	setflag FLAG_GOT_TYROGUE_FROM_KIYO
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message MtMortar_1F_Inside_Text_KiyoGotTyrogue
	waitmessage
	waitfanfare
	waitbuttonpress
	textcolor NPC_TEXT_COLOR_MALE
MtMortar_1F_Inside_EventScript_KiyoAfter::
	goto_if_not_defeated TRAINER_KARATE_KING_KIYO, MtMortar_1F_Inside_EventScript_KiyoAgain
	msgbox MtMortar_1F_Inside_Text_KiyoAfter
	release
	end

MtMortar_1F_Inside_EventScript_KiyoAgain::
	msgbox MtMortar_1F_Inside_Text_KiyoAgain
	trainerbattle_no_intro TRAINER_KARATE_KING_KIYO, MtMortar_1F_Inside_Text_KiyoDefeat
	lock
	faceplayer
	msgbox MtMortar_1F_Inside_Text_KiyoAfter
	release
	end

MtMortar_1F_Inside_EventScript_KiyoPartyFull::
	msgbox MtMortar_1F_Inside_Text_KiyoPartyFull
	release
	end
