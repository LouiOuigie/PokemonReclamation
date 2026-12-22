Route36_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Route36_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, Route36_OnResume
	.byte 0

@ Floria stands by the odd tree until the player meets her, goes back to the Flower Shop, comes
@ back after the player has talked to her there, and leaves for good once her sister has lent
@ the SQUIRTBOTTLE (Crystal's EVENT_FLORIA_AT_SUDOWOODO, worked out on entry).
Route36_OnTransition::
	setflag FLAG_TEMP_3                              @ Suicune, there after Route 42's sighting
	call_if_eq VAR_MAP_SCENE_ROUTE42, 1, Route36_EventScript_ShowSuicune
	setflag FLAG_HIDE_ROUTE36_FLORIA
	goto_if_set FLAG_GOT_SQUIRTBOTTLE, Route36_EventScript_End
	goto_if_set FLAG_TALKED_TO_FLORIA_AT_FLOWER_SHOP, Route36_EventScript_ShowFloria
	goto_if_set FLAG_MET_FLORIA, Route36_EventScript_End
Route36_EventScript_ShowFloria::
	clearflag FLAG_HIDE_ROUTE36_FLORIA
Route36_EventScript_End::
	end

Route36_OnResume::
	call_if_set FLAG_SYS_SPECIAL_WILD_BATTLE, Route36_EventScript_RemoveSudowoodo
	end

Route36_EventScript_RemoveSudowoodo::
	removeobject LOCALID_ROUTE36_SUDOWOODO
	return

@ ---------------------------------------------------------------------------
@ The odd tree: a level 28 SUDOWOODO (Crystal's 20, +8), woken with the SQUIRTBOTTLE from the
@ Flower Shop. It is gone after the battle whatever the outcome (Crystal: it flees if you run).
Route36_EventScript_Sudowoodo::
	lock
	goto_if_unset FLAG_GOT_SQUIRTBOTTLE, Route36_EventScript_SudowoodoShake
	msgbox Route36_Text_UseSquirtbottle, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route36_EventScript_ReleaseEnd
	msgbox Route36_Text_UsedSquirtbottle
	closemessage
	playse SE_M_SANDSTORM
	applymovement LOCALID_ROUTE36_SUDOWOODO, Route36_Movement_SudowoodoShake
	waitmovement 0
	msgbox Route36_Text_SudowoodoAttacked
	closemessage
	setwildbattle SPECIES_SUDOWOODO, 28
	waitse
	playmoncry SPECIES_SUDOWOODO, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_FOUGHT_SUDOWOODO
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	dowildbattle
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	release
	end

Route36_EventScript_SudowoodoShake::
	playse SE_M_SANDSTORM
	applymovement LOCALID_ROUTE36_SUDOWOODO, Route36_Movement_SudowoodoShake
	waitmovement 0
Route36_EventScript_ReleaseEnd::
	release
	end

@ The sprite's face-left frame leans, face-down stands up straight (see tools/gen/route36.py).
Route36_Movement_SudowoodoShake::
	face_left
	delay_4
	face_right
	delay_4
	face_left
	delay_4
	face_right
	delay_4
	face_down
	step_end

@ ---------------------------------------------------------------------------
Route36_EventScript_Floria::
	lock
	faceplayer
	goto_if_set FLAG_TALKED_TO_FLORIA_AT_FLOWER_SHOP, Route36_EventScript_FloriaAgain
	setflag FLAG_MET_FLORIA
	msgbox Route36_Text_Floria1
	closemessage
	goto_if_eq VAR_FACING, DIR_NORTH, Route36_EventScript_FloriaLeaveAround
	applymovement LOCALID_ROUTE36_FLORIA, Route36_Movement_FloriaLeave
	waitmovement 0
	removeobject LOCALID_ROUTE36_FLORIA
	release
	end

Route36_EventScript_FloriaLeaveAround::
	applymovement LOCALID_ROUTE36_FLORIA, Route36_Movement_FloriaLeaveAround
	waitmovement 0
	removeobject LOCALID_ROUTE36_FLORIA
	release
	end

Route36_EventScript_FloriaAgain::
	msgbox Route36_Text_Floria2
	release
	end

Route36_Movement_FloriaLeave::
	walk_down
	walk_down
	walk_down
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

@ The player stands below her: step aside first.
Route36_Movement_FloriaLeaveAround::
	walk_left
	walk_down
	walk_down
	walk_down
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

@ ---------------------------------------------------------------------------
@ Gives HM06 ROCK SMASH, not Crystal's TM08: in Gen 3 ROCK SMASH is HM06 (TM08 is BULK UP), an
@ exception to the same-number rule that the project owner chose. Johto needs no badge for it.
Route36_EventScript_RockSmashGuy::
	lock
	faceplayer
	goto_if_set FLAG_GOT_HM06_FROM_ROUTE36_MAN, Route36_EventScript_RockSmashGuyExplain
	goto_if_set FLAG_FOUGHT_SUDOWOODO, Route36_EventScript_RockSmashGuyGive
	msgbox Route36_Text_RockSmashGuy1
	release
	end

Route36_EventScript_RockSmashGuyGive::
	msgbox Route36_Text_RockSmashGuy2
	checkitemspace ITEM_HM06
	goto_if_eq VAR_RESULT, FALSE, Route36_EventScript_ReleaseEnd
	giveitem_msg Route36_Text_ReceivedHM06, ITEM_HM06, 1, MUS_OBTAIN_KEY_ITEM
	setflag FLAG_GOT_HM06_FROM_ROUTE36_MAN
Route36_EventScript_RockSmashGuyExplain::
	msgbox Route36_Text_RockSmashGuy3
	release
	end

Route36_EventScript_Lass::
	lock
	faceplayer
	goto_if_set FLAG_FOUGHT_SUDOWOODO, Route36_EventScript_LassAfter
	msgbox Route36_Text_Lass
	release
	end

Route36_EventScript_LassAfter::
	msgbox Route36_Text_LassAfter
	release
	end

@ Arthur of Thursday is here every day for now (no clock yet) and gives the HARD STONE once.
Route36_EventScript_Arthur::
	lock
	faceplayer
	goto_if_set FLAG_GOT_HARD_STONE_FROM_ARTHUR, Route36_EventScript_ArthurAfter
	goto_if_set FLAG_MET_ARTHUR, Route36_EventScript_ArthurGive
	msgbox Route36_Text_MeetArthur
	setflag FLAG_MET_ARTHUR
Route36_EventScript_ArthurGive::
	msgbox Route36_Text_ArthurGivesGift
	checkitemspace ITEM_HARD_STONE
	goto_if_eq VAR_RESULT, FALSE, Route36_EventScript_ReleaseEnd
	giveitem_msg Route36_Text_ReceivedHardStone, ITEM_HARD_STONE
	setflag FLAG_GOT_HARD_STONE_FROM_ARTHUR
	msgbox Route36_Text_ArthurGaveGift
	release
	end

Route36_EventScript_ArthurAfter::
	msgbox Route36_Text_ArthurAfter
	release
	end

@ ---------------------------------------------------------------------------
@ Trainers. Levels are Crystal's +8 (docs/adr/0004); both have VS Seeker rematches, Alan with
@ Crystal's later (phone rematch) teams.
Route36_EventScript_Mark::
	trainerbattle_single TRAINER_PSYCHIC_MARK, Route36_Text_MarkIntro, Route36_Text_MarkDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route36_EventScript_MarkRematch
	msgbox Route36_Text_MarkPostBattle, MSGBOX_AUTOCLOSE
	end

Route36_EventScript_MarkRematch::
	trainerbattle_rematch TRAINER_PSYCHIC_MARK, Route36_Text_MarkRematchIntro, Route36_Text_MarkDefeat
	msgbox Route36_Text_MarkPostBattle, MSGBOX_AUTOCLOSE
	end

Route36_EventScript_Alan::
	trainerbattle_single TRAINER_SCHOOL_KID_ALAN, Route36_Text_AlanIntro, Route36_Text_AlanDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, Route36_EventScript_AlanRematch
	msgbox Route36_Text_AlanPostBattle, MSGBOX_AUTOCLOSE
	end

Route36_EventScript_AlanRematch::
	trainerbattle_rematch TRAINER_SCHOOL_KID_ALAN, Route36_Text_AlanRematchIntro, Route36_Text_AlanDefeat
	msgbox Route36_Text_AlanPostBattle, MSGBOX_AUTOCLOSE
	end

@ ---------------------------------------------------------------------------
Route36_EventScript_RouteSign::
	msgbox Route36_Text_RouteSign, MSGBOX_SIGN
	end

Route36_EventScript_RuinsNorthSign::
	msgbox Route36_Text_RuinsNorthSign, MSGBOX_SIGN
	end

Route36_EventScript_TrainerTips1::
	msgbox Route36_Text_TrainerTips1, MSGBOX_SIGN
	end

Route36_EventScript_TrainerTips2::
	msgbox Route36_Text_TrainerTips2, MSGBOX_SIGN
	end

Route36_EventScript_ShowSuicune::
	clearflag FLAG_TEMP_3
	return

@ Pokémon Reclamation: Crystal's Route 36 sighting (after Route 42's): Suicune bounds away; it goes back to
@ Cianwood (VAR_MAP_SCENE_CIANWOOD_CITY 2, no Eusine this time) and the loop starts again.
Route36_EventScript_Suicune::
	lockall
	playse SE_PIN
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	playse SE_WARP_OUT
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_ROUTE36_SUICUNE, Route36_Movement_SuicuneBoundsAway
	waitmovement LOCALID_ROUTE36_SUICUNE
	removeobject LOCALID_ROUTE36_SUICUNE
	setflag FLAG_TEMP_3
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	setvar VAR_MAP_SCENE_ROUTE42, 0
	setvar VAR_MAP_SCENE_CIANWOOD_CITY, 2
	clearflag FLAG_HIDE_CIANWOOD_CITY_SUICUNE
	delay 10
	releaseall
	end

@ Crystal's: three fast jumps down and three right, over the trees.
Route36_Movement_SuicuneBoundsAway::
	jump_down
	jump_down
	jump_down
	jump_right
	jump_right
	jump_right
	step_end
