Hoenn_GraniteCave_StevensRoom_MapScripts::
	.byte 0

StoneEcho::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox StoneEcho_Text, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, StoneEcho_Retry
	msgbox StoneEcho_Solved, MSGBOX_DEFAULT
	release
	end

StoneEcho_Retry:
	msgbox StoneEcho_Hint, MSGBOX_DEFAULT
	release
	end

StoneEcho_Hint::
	.string "Ask him in the cave off\pROUTE 103. He still counts\nevery echo.$"
StoneEcho_Solved::
	.string "Half as many! The cracks in\pthis granite send his sound\nback from four directions.$"

StoneEcho_Text::
	.string "A hiker counted four echoes.\pDid ALTERING CAVE give him\ntwice as many?$"
