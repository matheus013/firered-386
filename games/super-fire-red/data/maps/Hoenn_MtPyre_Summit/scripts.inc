Hoenn_MtPyre_Summit_MapScripts::
	.byte 0

AshBell_MtPyre_Summit_Talk::
@ VAR_0x40E3: 0 idle, 1 ash, 2 bell, 3 report, 4 paid.
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x40E3, 0, AshBell_MtPyre_Summit_Hint
	goto_if_eq VAR_0x40E3, 1, AshBell_MtPyre_Summit_Sand
	goto_if_eq VAR_0x40E3, 3, AshBell_MtPyre_Summit_Home
	goto_if_ge VAR_0x40E3, 4, AshBell_MtPyre_Summit_Done
	msgbox AshBell_MtPyre_Summit_AskLine, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AshBell_MtPyre_Summit_No
	setvar VAR_0x40E3, 3
	goto AshBell_MtPyre_Summit_Off

AshBell_MtPyre_Summit_Hint:
	msgbox AshBell_MtPyre_Summit_HintLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MtPyre_Summit_Sand:
	msgbox AshBell_MtPyre_Summit_SandLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MtPyre_Summit_No:
	msgbox AshBell_MtPyre_Summit_NoLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MtPyre_Summit_Off:
	msgbox AshBell_MtPyre_Summit_OffLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MtPyre_Summit_Home:
	msgbox AshBell_MtPyre_Summit_HomeLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MtPyre_Summit_Done:
	msgbox AshBell_MtPyre_Summit_DoneLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MtPyre_Summit_HintLine::
	.string "Something keeps ringing our\nbell. Ask STEVEN for help at\pMETEOR FALLS on ROUTE 114.$"

AshBell_MtPyre_Summit_SandLine::
	.string "Try the ash on 4F of MIRAGE\nTOWER. A magnet might be there.$"

AshBell_MtPyre_Summit_AskLine::
	.string "The bell rings by itself!\nShould I remove the magnet?$"

AshBell_MtPyre_Summit_NoLine::
	.string "The rope is still. What else\ncould move the clapper?$"

AshBell_MtPyre_Summit_OffLine::
	.string "The bell stopped! I see the\nship turning from the reef.\pTell STEVEN at METEOR FALLS\nwe found the stolen magnet!$"

AshBell_MtPyre_Summit_HomeLine::
	.string "Report to STEVEN in his cave\nat METEOR FALLS.$"

AshBell_MtPyre_Summit_DoneLine::
	.string "Listen. Only the tide and the\nwind. Thank you!$"
