Hoenn_DesertUnderpass_MapScripts::
	.byte 0

Underpass_Inspect::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_set FLAG_HIDE_HOENN_UNDERPASS_FOSSIL, Underpass_End
	goto_if_set FLAG_GOT_DOME_FOSSIL, Underpass_Helix
	goto_if_set FLAG_GOT_HELIX_FOSSIL, Underpass_Dome
	msgbox Underpass_Text_Moon, MSGBOX_DEFAULT
	goto Underpass_End

Underpass_Helix::
	giveitem ITEM_HELIX_FOSSIL
	goto Underpass_Check

Underpass_Dome::
	giveitem ITEM_DOME_FOSSIL
Underpass_Check::
	goto_if_eq VAR_RESULT, FALSE, Underpass_End
	setflag FLAG_HIDE_HOENN_UNDERPASS_FOSSIL
	removeobject 1
Underpass_End::
	release
	end

Underpass_Text_Moon::
	.string "A fossil! Study the fossils in\nMT. MOON before digging here.$"
