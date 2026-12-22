NationalPark_MapScripts::
	.byte 0

NationalPark_EventScript_Lass::
	msgbox NationalPark_Text_Lass, MSGBOX_NPC
	end

NationalPark_EventScript_PokefanF::
	msgbox NationalPark_Text_PokefanF, MSGBOX_NPC
	end

NationalPark_EventScript_Teacher::
	lock
	faceplayer
	goto_if_set FLAG_GOT_QUICK_CLAW_FROM_PARK_TEACHER, NationalPark_EventScript_GotQuickClaw
	msgbox NationalPark_Text_Teacher
	checkitemspace ITEM_QUICK_CLAW
	goto_if_eq VAR_RESULT, FALSE, NationalPark_EventScript_NoRoom
	giveitem_msg NationalPark_Text_ReceivedQuickClaw, ITEM_QUICK_CLAW
	setflag FLAG_GOT_QUICK_CLAW_FROM_PARK_TEACHER
NationalPark_EventScript_GotQuickClaw::
	msgbox NationalPark_Text_QuickClaw
	release
	end

NationalPark_EventScript_NoRoom::
	msgbox NationalPark_Text_BagFull
	release
	end

NationalPark_EventScript_Youngster1::
	msgbox NationalPark_Text_Youngster1, MSGBOX_NPC
	end

NationalPark_EventScript_Youngster2::
	msgbox NationalPark_Text_Youngster2, MSGBOX_NPC
	end

NationalPark_EventScript_Teacher2::
	msgbox NationalPark_Text_Teacher2, MSGBOX_NPC
	end

NationalPark_EventScript_Persian::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_PERSIAN, CRY_MODE_NORMAL
	msgbox NationalPark_Text_Persian
	waitmoncry
	release
	end

NationalPark_EventScript_GameboyKid::
	msgbox NationalPark_Text_GameboyKid, MSGBOX_NPC
	applymovement LOCALID_NATIONAL_PARK_GBA_KID, Common_Movement_FaceDown
	waitmovement 0
	end

NationalPark_EventScript_Jack::
	trainerbattle_single TRAINER_SCHOOL_KID_JACK, NationalPark_Text_JackIntro, NationalPark_Text_JackDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, NationalPark_EventScript_JackRematch
	msgbox NationalPark_Text_JackPostBattle, MSGBOX_AUTOCLOSE
	end

NationalPark_EventScript_JackRematch::
	trainerbattle_rematch TRAINER_SCHOOL_KID_JACK, NationalPark_Text_JackIntro, NationalPark_Text_JackDefeat
	msgbox NationalPark_Text_JackPostBattle, MSGBOX_AUTOCLOSE
	end

NationalPark_EventScript_Beverly::
	trainerbattle_single TRAINER_POKEFAN_BEVERLY, NationalPark_Text_BeverlyIntro, NationalPark_Text_BeverlyDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, NationalPark_EventScript_BeverlyRematch
	msgbox NationalPark_Text_BeverlyPostBattle, MSGBOX_AUTOCLOSE
	end

NationalPark_EventScript_BeverlyRematch::
	trainerbattle_rematch TRAINER_POKEFAN_BEVERLY, NationalPark_Text_BeverlyIntro, NationalPark_Text_BeverlyDefeat
	msgbox NationalPark_Text_BeverlyPostBattle, MSGBOX_AUTOCLOSE
	end

NationalPark_EventScript_William::
	trainerbattle_single TRAINER_POKEFAN_WILLIAM, NationalPark_Text_WilliamIntro, NationalPark_Text_WilliamDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, NationalPark_EventScript_WilliamRematch
	msgbox NationalPark_Text_WilliamPostBattle, MSGBOX_AUTOCLOSE
	end

NationalPark_EventScript_WilliamRematch::
	trainerbattle_rematch TRAINER_POKEFAN_WILLIAM, NationalPark_Text_WilliamIntro, NationalPark_Text_WilliamDefeat
	msgbox NationalPark_Text_WilliamPostBattle, MSGBOX_AUTOCLOSE
	end

NationalPark_EventScript_Krise::
	trainerbattle_single TRAINER_LASS_KRISE, NationalPark_Text_KriseIntro, NationalPark_Text_KriseDefeat
	specialvar VAR_RESULT, ShouldTryRematchBattle
	goto_if_eq VAR_RESULT, TRUE, NationalPark_EventScript_KriseRematch
	msgbox NationalPark_Text_KrisePostBattle, MSGBOX_AUTOCLOSE
	end

NationalPark_EventScript_KriseRematch::
	trainerbattle_rematch TRAINER_LASS_KRISE, NationalPark_Text_KriseIntro, NationalPark_Text_KriseDefeat
	msgbox NationalPark_Text_KrisePostBattle, MSGBOX_AUTOCLOSE
	end

@ The signs, also NationalPark_BugContest's.
NationalPark_EventScript_RelaxationSquareSign::
	msgbox NationalPark_Text_RelaxationSquareSign, MSGBOX_SIGN
	end

NationalPark_EventScript_BattleNoticeSign::
	msgbox NationalPark_Text_BattleNoticeSign, MSGBOX_SIGN
	end

NationalPark_EventScript_TrainerTipsSign::
	msgbox NationalPark_Text_TrainerTipsSign, MSGBOX_SIGN
	end
