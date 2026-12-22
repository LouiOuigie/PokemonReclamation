Route26_DayOfWeekSiblingsHouse_MapScripts::
	.byte 0

@ Crystal's note (a POKeDEX sprite on the table there; here the table itself is read, from any side).
Route26_DayOfWeekSiblingsHouse_EventScript_Note::
	lockall
	msgbox Route26_DayOfWeekSiblingsHouse_Text_ReadIt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route26_DayOfWeekSiblingsHouse_EventScript_Done
	msgbox Route26_DayOfWeekSiblingsHouse_Text_Letter, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Route26_DayOfWeekSiblingsHouse_EventScript_Done
	msgbox Route26_DayOfWeekSiblingsHouse_Text_List
Route26_DayOfWeekSiblingsHouse_EventScript_Done::
	releaseall
	end
