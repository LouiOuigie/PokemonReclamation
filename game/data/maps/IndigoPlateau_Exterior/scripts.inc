IndigoPlateau_Exterior_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IndigoPlateau_Exterior_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, IndigoPlateau_Exterior_OnLoad
	map_script MAP_SCRIPT_ON_FRAME_TABLE, IndigoPlateau_Exterior_OnFrame
	.byte 0

@ Pokémon Reclamation: Route 23's script draws Johto's Victory Road door at its (15,0), but runs only once
@ the player is on Route 23, when that cell is already on screen as plain rock. The Plateau is 20
@ rows tall, so the same cell is its (15,20): draw the door from here too, on the same conditions.
IndigoPlateau_Exterior_OnLoad::
	goto_if_set FLAG_LOCKOUT_ACTIVE, IndigoPlateau_Exterior_EventScript_DrawJohtoMouth
	goto_if_eq VAR_KANTO_OPEN, 1, IndigoPlateau_Exterior_EventScript_DrawJohtoMouth
	end

IndigoPlateau_Exterior_EventScript_DrawJohtoMouth::
	setmetatile 15, 20, 0x0A9, 0
	end

IndigoPlateau_Exterior_OnTransition::
	setworldmapflag FLAG_WORLD_MAP_INDIGO_PLATEAU_EXTERIOR
	call_if_eq VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR, 1, IndigoPlateau_Exterior_EventScript_PlayCreditsMusic
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	call_if_eq VAR_RECLAMATION_SCENE, 7, IndigoPlateau_Exterior_EventScript_TryShowSummit
	end

IndigoPlateau_Exterior_EventScript_PlayCreditsMusic::
	playbgm MUS_CREDITS, 0
	return

IndigoPlateau_Exterior_OnFrame::
	map_script_2 VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR, 1, IndigoPlateau_Exterior_EventScript_Credits
	map_script_2 VAR_TEMP_4, 2, IndigoPlateau_Exterior_EventScript_SummitLanded
	map_script_2 VAR_TEMP_4, 3, IndigoPlateau_Exterior_EventScript_SummitMiddle
	.2byte 0


@ After beating the champion, you are warped to the main
@ entrance of Indigo Plateau. This script starts running
@ immediately after your walking animation.
@ The script is timed to the music.
IndigoPlateau_Exterior_EventScript_Credits::
	lockall
	delay 105

	@ Rival exits building. Spawn a dummy object to lock the camera.
	opendoor 11, 6
	waitdooranim
	special SpawnCameraObject
	addobject LOCALID_CREDITS_RIVAL
	applymovement LOCALID_CREDITS_RIVAL, IndigoPlateau_Exterior_Movement_RivalExitBuilding
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_PushPlayerOutOfWay
	waitmovement 0
	closedoor 11, 6
	waitdooranim

	@ Rival runs off
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_PlayerWatchRivalLeave
	applymovement LOCALID_CREDITS_RIVAL, IndigoPlateau_Exterior_Movement_RivalLeave
	waitmovement 0
	delay 100

	@ Oak exits building
	opendoor 11, 6
	waitdooranim
	addobject LOCALID_CREDITS_PROF_OAK
	applymovement LOCALID_CREDITS_PROF_OAK, IndigoPlateau_Exterior_Movement_OakExitBuilding
	waitmovement 0
	closedoor 11, 6
	waitdooranim
	delay 160

	@ Oak looks at player, then walks off
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_PlayerWatchOakLeave
	applymovement LOCALID_CREDITS_PROF_OAK, IndigoPlateau_Exterior_Movement_OakLeave
	waitmovement 0
	delay 100

	@ Player begin to leave
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_PlayerBeginLeave
	waitmovement 0
	delay 155
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_PlayerFaceLeague
	waitmovement 0
	delay 90

	@ Player runs off
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_PlayerTurnAround
	waitmovement 0
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_PlayerLeave
	waitmovement 0

	@ Reset the map state and roll the credits
	special RemoveCameraObject
	setvar VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR, 0
	removeobject LOCALID_CREDITS_RIVAL
	removeobject LOCALID_CREDITS_PROF_OAK
	special DoCredits
	waitstate
	releaseall
	end

IndigoPlateau_Exterior_Movement_PlayerLeave::
	player_run_down
	player_run_down
	player_run_down
	player_run_down
	player_run_down
	player_run_down
	step_end

@ Unused
IndigoPlateau_Exterior_Movement_PlayerExitBuilding::
	walk_down
	walk_down
	step_end

IndigoPlateau_Exterior_Movement_PlayerWatchRivalLeave::
	delay_16
	delay_4
	walk_in_place_faster_down
	step_end

IndigoPlateau_Exterior_Movement_PlayerWatchOakLeave::
	delay_8
	walk_in_place_faster_right
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	walk_in_place_faster_down
	step_end

IndigoPlateau_Exterior_Movement_PlayerBeginLeave::
	walk_right
	delay_16
	walk_down
	walk_down
	delay_16
	delay_16
	step_end

IndigoPlateau_Exterior_Movement_PlayerTurnAround::
	walk_in_place_faster_down
	step_end

IndigoPlateau_Exterior_Movement_PushPlayerOutOfWay::
	face_right
	lock_facing_direction
	walk_left
	unlock_facing_direction
	step_end

IndigoPlateau_Exterior_Movement_PlayerFaceLeague::
	walk_in_place_faster_up
	step_end

IndigoPlateau_Exterior_Movement_RivalLeave::
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

IndigoPlateau_Exterior_Movement_RivalExitBuilding::
	walk_fast_down
	step_end

IndigoPlateau_Exterior_Movement_OakLeave::
	walk_in_place_faster_left
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	walk_in_place_faster_down
	delay_16
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

IndigoPlateau_Exterior_Movement_OakExitBuilding::
	walk_down
	step_end

@ ---- Pokémon Reclamation, the Masters League's summit (the project owner's, 2026-12-17; docs/masters-league-plan.md).
@ FLAG_TEMP_3 hides everybody, FLAG_TEMP_4 GIOVANNI, who comes last. VAR_TEMP_4: 1 the player comes up the
@ stairs to the triggers on row 13, 2 they left the Center and stand among the guests by the door (the screen
@ fades and they start from the stairs), 3 they start from the stairs: they were there already, or they flew
@ in (to (11,7), behind LANCE) and land by the arches instead. ----
IndigoPlateau_Exterior_EventScript_TryShowSummit::
	goto_if_ge VAR_MASTERS_LEAGUE, 2, EventScript_Return
	clearflag FLAG_TEMP_3
	setvar VAR_TEMP_4, 1
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_eq VAR_0x8005, 12, IndigoPlateau_Exterior_EventScript_SummitFromStairs
	goto_if_ge VAR_0x8005, 13, EventScript_Return
	goto_if_eq VAR_0x8005, 7, IndigoPlateau_Exterior_EventScript_SummitFlewIn
	setvar VAR_TEMP_4, 2
	return

IndigoPlateau_Exterior_EventScript_SummitFlewIn::
	setvar VAR_0x8004, 11
	setvar VAR_0x8005, 12
	special SetPlayerArrivalPos
	setvar VAR_TEMP_4, 3
	return

IndigoPlateau_Exterior_EventScript_SummitFromStairs::
	setvar VAR_TEMP_4, 3
	return

IndigoPlateau_Exterior_EventScript_SummitLanded::
	lockall
	warp MAP_INDIGO_PLATEAU_EXTERIOR, 11, 12
	waitstate
	releaseall
	end

IndigoPlateau_Exterior_EventScript_SummitFromLeft::
	lockall
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_SummitFromLeft
	waitmovement 0
	goto IndigoPlateau_Exterior_EventScript_Summit

IndigoPlateau_Exterior_EventScript_SummitFromMiddle::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkUp2
	waitmovement 0
	goto IndigoPlateau_Exterior_EventScript_Summit

IndigoPlateau_Exterior_EventScript_SummitFromRight::
	lockall
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_SummitFromRight
	waitmovement 0
	goto IndigoPlateau_Exterior_EventScript_Summit

IndigoPlateau_Exterior_EventScript_SummitMiddle::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkUp
	waitmovement 0
IndigoPlateau_Exterior_EventScript_Summit::
	setvar VAR_TEMP_4, 4
	textcolor NPC_TEXT_COLOR_MALE
	applymovement LOCALID_SUMMIT_GOLD, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	msgbox IndigoPlateau_Exterior_Text_SummitGoldGreets
	applymovement LOCALID_SUMMIT_GOLD, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox IndigoPlateau_Exterior_Text_SummitLanceWelcome
	closemessage
	applymovement LOCALID_SUMMIT_MAY, IndigoPlateau_Exterior_Movement_SummitHop
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox IndigoPlateau_Exterior_Text_SummitMay
	textcolor NPC_TEXT_COLOR_MALE
	msgbox IndigoPlateau_Exterior_Text_SummitBrendan
	msgbox IndigoPlateau_Exterior_Text_SummitSilver
	msgbox IndigoPlateau_Exterior_Text_SummitLanceLeaf
	closemessage
	applymovement LOCALID_SUMMIT_LEAF, IndigoPlateau_Exterior_Movement_SummitHop
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox IndigoPlateau_Exterior_Text_SummitLeaf
	textcolor NPC_TEXT_COLOR_MALE
	msgbox IndigoPlateau_Exterior_Text_SummitLanceOneMissing
	closemessage
	delay 30
	playbgm MUS_ENCOUNTER_ROCKET, 0
	addobject LOCALID_SUMMIT_GIOVANNI
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_BLUE, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_LANCE, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_BROCK, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_MISTY, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_LT_SURGE, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_ERIKA, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_KOGA, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_SABRINA, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_BLAINE, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_GOLD, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_BRENDAN, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_MAY, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_SILVER, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_LEAF, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_SUMMIT_GIOVANNI, IndigoPlateau_Exterior_Movement_SummitGiovanniArrives
	waitmovement LOCALID_SUMMIT_GIOVANNI
	applymovement LOCALID_SUMMIT_MISTY, Common_Movement_ExclamationMark
	playse SE_PIN
	waitmovement 0
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox IndigoPlateau_Exterior_Text_SummitMistyGiovanni
	textcolor NPC_TEXT_COLOR_MALE
	msgbox IndigoPlateau_Exterior_Text_SummitGiovanni
	closemessage
	fadedefaultbgm
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SUMMIT_BLUE, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SUMMIT_GIOVANNI, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_SUMMIT_GOLD, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SUMMIT_BRENDAN, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SUMMIT_MAY, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_SUMMIT_BROCK, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_SUMMIT_MISTY, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_SUMMIT_LT_SURGE, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_SUMMIT_ERIKA, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_SUMMIT_KOGA, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_SUMMIT_SABRINA, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_SUMMIT_BLAINE, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_SUMMIT_SILVER, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_SUMMIT_LEAF, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	msgbox IndigoPlateau_Exterior_Text_SummitLanceConfession
	msgbox IndigoPlateau_Exterior_Text_SummitBrock
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox IndigoPlateau_Exterior_Text_SummitMisty
	textcolor NPC_TEXT_COLOR_MALE
	msgbox IndigoPlateau_Exterior_Text_SummitLanceMasters
	closemessage
	playbgm MUS_ENCOUNTER_RIVAL, 0
	applymovement LOCALID_SUMMIT_BLUE, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	msgbox IndigoPlateau_Exterior_Text_SummitBlue
	closemessage
	applymovement LOCALID_PLAYER, IndigoPlateau_Exterior_Movement_SummitWatchBlueLeave
	applymovement LOCALID_SUMMIT_BLUE, IndigoPlateau_Exterior_Movement_SummitBlueLeaves
	waitmovement 0
	removeobject LOCALID_SUMMIT_BLUE
	fadedefaultbgm
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox IndigoPlateau_Exterior_Text_SummitLanceRules
	textcolor NPC_TEXT_COLOR_FEMALE
	msgbox IndigoPlateau_Exterior_Text_SummitLeafSeat
	textcolor NPC_TEXT_COLOR_MALE
	applymovement LOCALID_SUMMIT_GOLD, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	msgbox IndigoPlateau_Exterior_Text_SummitGoldRace
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_SUMMIT_LANCE
	removeobject LOCALID_SUMMIT_BROCK
	removeobject LOCALID_SUMMIT_MISTY
	removeobject LOCALID_SUMMIT_LT_SURGE
	removeobject LOCALID_SUMMIT_ERIKA
	removeobject LOCALID_SUMMIT_KOGA
	removeobject LOCALID_SUMMIT_SABRINA
	removeobject LOCALID_SUMMIT_BLAINE
	removeobject LOCALID_SUMMIT_GOLD
	removeobject LOCALID_SUMMIT_BRENDAN
	removeobject LOCALID_SUMMIT_MAY
	removeobject LOCALID_SUMMIT_SILVER
	removeobject LOCALID_SUMMIT_LEAF
	removeobject LOCALID_SUMMIT_GIOVANNI
	special OpenMastersLeague
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 40
	fadescreen FADE_FROM_BLACK
	releaseall
	end

IndigoPlateau_Exterior_Movement_SummitFromLeft::
	walk_right
	walk_up
	walk_up
	step_end

IndigoPlateau_Exterior_Movement_SummitFromRight::
	walk_left
	walk_up
	walk_up
	step_end

IndigoPlateau_Exterior_Movement_SummitHop::
	jump_in_place_up
	step_end

IndigoPlateau_Exterior_Movement_SummitGiovanniArrives::
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_right
	walk_right
	walk_up
	walk_in_place_faster_left
	step_end

IndigoPlateau_Exterior_Movement_SummitBlueLeaves::
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

IndigoPlateau_Exterior_Movement_SummitWatchBlueLeave::
	delay_16
	walk_in_place_faster_down
	step_end

@ The agent's words, to be adjusted after play
IndigoPlateau_Exterior_Text_SummitGoldGreets::
    .string "GOLD: {PLAYER}! Over here!\p"
    .string "I told you they were waiting!$"

IndigoPlateau_Exterior_Text_SummitLanceWelcome::
    .string "LANCE: {PLAYER}. Good. Now we are\n"
    .string "nearly all here.\p"
    .string "Look around you. The GYM LEADERS\n"
    .string "of KANTO. SILVER, of the JOHTO\l"
    .string "LEAGUE.\p"
    .string "And from across the sea, two\n"
    .string "TRAINERS of the HOENN LEAGUE.$"

IndigoPlateau_Exterior_Text_SummitMay::
    .string "MAY: Hi! I'm MAY! They said they'd\n"
    .string "send HOENN's two best!$"

IndigoPlateau_Exterior_Text_SummitBrendan::
    .string "BRENDAN: Its best, and MAY.\p"
    .string "I'm BRENDAN. I hear you're the one\n"
    .string "to beat.$"

IndigoPlateau_Exterior_Text_SummitSilver::
    .string "SILVER: …Hmph. I'm only here\n"
    .string "because you are, {PLAYER}.$"

@ LEAF (the project owner, 2026-12-22): she took the Champion's seat while the player was in JOHTO.
@ A cunning trickster who grows protective, after Green of the POKeMON ADVENTURES comics.
IndigoPlateau_Exterior_Text_SummitLanceLeaf::
    .string "LANCE: And LEAF. While you were\n"
    .string "away in JOHTO, {PLAYER}, she took\l"
    .string "the seat of KANTO's CHAMPION.$"

IndigoPlateau_Exterior_Text_SummitLeaf::
    .string "LEAF: So you're {PLAYER}! I've been\n"
    .string "keeping your seat warm.\p"
    .string "Don't worry. I only spent a little\n"
    .string "of the prize money. Tee-hee!$"

IndigoPlateau_Exterior_Text_SummitLeafSeat::
    .string "LEAF: So my seat belongs to nobody\n"
    .string "now? Finders keepers, then.\p"
    .string "See you around, {PLAYER}!$"

IndigoPlateau_Exterior_Text_SummitLanceOneMissing::
    .string "LANCE: One LEADER is missing. He\n"
    .string "said he would come…$"

IndigoPlateau_Exterior_Text_SummitMistyGiovanni::
    .string "MISTY: GIOVANNI?!$"

IndigoPlateau_Exterior_Text_SummitGiovanni::
    .string "GIOVANNI: Put your POKé BALLS away.\n"
    .string "TEAM ROCKET is finished.\p"
    .string "I ran VIRIDIAN GYM once. I ran it\n"
    .string "badly.\p"
    .string "I am here to run it well.$"

IndigoPlateau_Exterior_Text_SummitLanceConfession::
    .string "LANCE: He asked me, and I agreed.\n"
    .string "Today KANTO needs all eight.\p"
    .string "{PLAYER}, the GYM LEADERS have\n"
    .string "something to confess to you.$"

IndigoPlateau_Exterior_Text_SummitBrock::
    .string "BROCK: When you came for my BADGE,\n"
    .string "you were a beginner. So I used the\l"
    .string "team I keep for beginners.\p"
    .string "All of us did.$"

IndigoPlateau_Exterior_Text_SummitMisty::
    .string "MISTY: You've never seen our real\n"
    .string "teams. Nobody has, in a GYM!$"

IndigoPlateau_Exterior_Text_SummitLanceMasters::
    .string "LANCE: No more holding back.\p"
    .string "Today the LEAGUE opens the\n"
    .string "MASTERS LEAGUE!\p"
    .string "Beat the eight LEADERS at their\n"
    .string "full strength, then the ELITE\l"
    .string "FOUR at theirs.\p"
    .string "Whoever stands above us all will\n"
    .string "be called the POKéMON MASTER.$"

IndigoPlateau_Exterior_Text_SummitBlue::
    .string "{RIVAL}: POKéMON MASTER? Heh.\n"
    .string "That's me you're talking about.\p"
    .string "You beat me here once, {PLAYER}.\n"
    .string "It should have been my seat.\p"
    .string "I'll prove who the real POKéMON\n"
    .string "MASTER is. I'm going to the top of\l"
    .string "MT. SILVER to train.\p"
    .string "Come and find me, if you ever get\n"
    .string "that far. Smell you later!$"

IndigoPlateau_Exterior_Text_SummitLanceRules::
    .string "LANCE: …Always in a hurry.\p"
    .string "Take the first seven GYMS in any\n"
    .string "order you like. GIOVANNI is last.\p"
    .string "Until you have beaten all eight,\n"
    .string "KANTO's ELITE FOUR will not\l"
    .string "receive you.\p"
    .string "And be ready. Every TRAINER in\n"
    .string "KANTO will have heard this by\l"
    .string "tonight.$"

IndigoPlateau_Exterior_Text_SummitGoldRace::
    .string "GOLD: I'm taking the challenge too,\n"
    .string "{PLAYER}! Race you!$"
