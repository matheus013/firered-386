Hoenn_MtChimney_MapScripts::
	.byte 0

Chimney_Researcher::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 9, Chimney_Wait
	goto_if_eq VAR_HOENN_STORY, 10, Chimney_Drill
	goto_if_eq VAR_HOENN_STORY, 11, Chimney_Pass
	goto_if_ge VAR_HOENN_STORY, 12, Chimney_Safe
	setvar VAR_HOENN_STORY, 10
	msgbox Chimney_Text_Warning, MSGBOX_DEFAULT
	release
	end

Chimney_Wait::
	msgbox Chimney_Text_Wait, MSGBOX_DEFAULT
	release
	end

Chimney_Safe::
	msgbox Chimney_Text_Safe, MSGBOX_DEFAULT
	release
	end

Chimney_Text_Warning::
	.string "The stolen charts match this\ncrater! MAGMA blocked a vent.\pOpen the BLUE valve deep in\nSEAFLOOR CAVERN on ROUTE 128.$"

Chimney_Text_Wait::
	.string "I need the missing charts from\nthe shipyard in SLATEPORT.$"

Chimney_Text_Safe::
	.string "The pressure is back to normal.\nYou saved the mountain!$"

Chimney_Pass::
	msgbox Chimney_Text_Tracks, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Chimney_Report
	msgbox Chimney_Text_Pass, MSGBOX_DEFAULT
Chimney_End:
	release
	end

Chimney_Report:
	msgbox Chimney_Text_Report, MSGBOX_DEFAULT
	goto Chimney_End

Chimney_Drill:
	msgbox Chimney_Text_Drill, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Chimney_Red
	msgbox Chimney_Text_Blue, MSGBOX_DEFAULT
	goto Chimney_End

Chimney_Red:
	msgbox Chimney_Text_Red, MSGBOX_DEFAULT
	goto Chimney_End

Chimney_Text_Drill::
	.string "Try this model first.\nRED feeds the furnace.\pWill you test BLUE instead?$"

Chimney_Text_Blue::
	.string "The needle dropped! BLUE\nlets the steam escape.\pDive on ROUTE 128. Tell the\nengineer not to open RED.$"

Chimney_Text_Red::
	.string "Look! The needle shot up!\nGood thing this is a model.\pUse BLUE in SEAFLOOR CAVERN.\nRED only adds more heat.$"

Chimney_Text_Tracks::
	.string "The steam cleared. I found\nboot prints in the ash!\pFollow the tracks? Say NO for\nthe pressure report.$"

Chimney_Text_Report::
	.string "The gauge is steady. The\nengineer is safe now.\pThe trail to JAGGED PASS is\nclear. Watch for MAGMA!$"

Chimney_Text_Pass::
	.string "The pressure is normal again!\pLook for the MAGMA hideout\non JAGGED PASS to the south.$"
