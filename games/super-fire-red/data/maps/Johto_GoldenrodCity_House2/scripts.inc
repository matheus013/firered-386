Johto_GoldenrodCity_House2_MapScripts::
	.byte 0

Johto_GoldenrodCity_House2_Resident::
	lock
	faceplayer
	msgbox Johto_GoldenrodCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_House2_Read::
	msgbox Johto_GoldenrodCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_GoldenrodCity_House2_Text_Tip::
	.string "I check the coach before I train.\nGreen means a stat gets a boost.$"

Johto_GoldenrodCity_House2_Text_Note::
	.string "Training chart\nRed marks the stat lowered.$"
