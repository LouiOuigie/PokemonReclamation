MtSilver_ItemRooms_MapScripts::
	.byte 0

@ ASH stands at the far end, above the WATERFALL. He asks; NO costs nothing, and he battles as often as asked.
MtSilver_ItemRooms_EventScript_Ash::
	lock
	faceplayer
	goto_if_defeated TRAINER_ASH_MT_SILVER, MtSilver_ItemRooms_EventScript_AshAgain
	msgbox MtSilver_ItemRooms_Text_AshIntro, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtSilver_ItemRooms_EventScript_AshNotNow
	msgbox MtSilver_ItemRooms_Text_AshYes
	trainerbattle_no_intro TRAINER_ASH_MT_SILVER, MtSilver_ItemRooms_Text_AshDefeat
	msgbox MtSilver_ItemRooms_Text_AshAfter
	release
	end

MtSilver_ItemRooms_EventScript_AshAgain::
	msgbox MtSilver_ItemRooms_Text_AshAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtSilver_ItemRooms_EventScript_AshNotNow
	msgbox MtSilver_ItemRooms_Text_AshYes
	trainerbattle_no_intro TRAINER_ASH_MT_SILVER, MtSilver_ItemRooms_Text_AshDefeat
	msgbox MtSilver_ItemRooms_Text_AshAgainAfter
	release
	end

MtSilver_ItemRooms_EventScript_AshNotNow::
	msgbox MtSilver_ItemRooms_Text_AshNotNow
	release
	end
