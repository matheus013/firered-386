Hoenn_MtChimney_MapScripts::
	.byte 0

Chimney_Researcher::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 9, Chimney_Wait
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
	msgbox Chimney_Text_Pass, MSGBOX_DEFAULT
	release
	end

Chimney_Text_Pass::
	.string "The pressure is normal again!\pLook for the MAGMA hideout\non JAGGED PASS to the south.$"
