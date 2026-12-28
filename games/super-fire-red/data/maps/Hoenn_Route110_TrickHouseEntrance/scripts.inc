Hoenn_Route110_TrickHouseEntrance_MapScripts::
	.byte 0

TrickHost::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_set FLAG_HOENN_TRICK_MAZE, TrickHost_Done
	msgbox TrickHost_Text_Hint, MSGBOX_NPC
	end

TrickHost_Done::
	msgbox TrickHost_Text_Clear, MSGBOX_NPC
	end

TrickHost_Text_Hint::
	.string "A wall can lie! Walk into the\nscroll behind the table.\pThe TRICK MASTER waits across\nthe maze, in the northeast.$"

TrickHost_Text_Clear::
	.string "You found the TRICK MASTER!\nThe maze is yours to explore.$"
