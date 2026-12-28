Hoenn_AquaHideout_B2F_MapScripts::
	.byte 0

Aqua_Dock::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 14, Aqua_Dock_Wait
	goto_if_gt VAR_HOENN_STORY, 14, Aqua_Dock_Done
	setvar VAR_HOENN_STORY, 15
	playse SE_DING_DONG
	msgbox Aqua_Dock_Text_Advance, MSGBOX_DEFAULT
	release
	end

Aqua_Dock_Wait::
	msgbox Aqua_Dock_Text_Wait, MSGBOX_DEFAULT
	release
	end

Aqua_Dock_Text_Wait::
	.string "The dock is shaking! Check the\nvalve on 4F in the MAGMA base.$"

Aqua_Dock_Text_Advance::
	.string "The sea is calm again!\nTwo signals are still active.\pGROUDON is on B1F of the\nCAVE OF ORIGIN.\pKYOGRE is deep inside\nSEAFLOOR CAVERN.$"

Aqua_Dock_Done::
	msgbox Aqua_Dock_Text_Done, MSGBOX_DEFAULT
	release
	end

Aqua_Dock_Text_Done::
	.string "Search the CAVE OF ORIGIN\nand SEAFLOOR CAVERN.$"
