Johto_GoldenrodCity_House1_MapScripts::
	.byte 0

Johto_GoldenrodCity_House1_Resident::
	lock
	faceplayer
	msgbox Johto_GoldenrodCity_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_House1_Read::
	msgbox Johto_GoldenrodCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_GoldenrodCity_House1_Text_Tip::
	.string "Going to AZALEA? Follow ROUTE 34\nsouth through ILEX FOREST.$"

Johto_GoldenrodCity_House1_Text_Note::
	.string "A city directory\nThe north gate leads to ROUTE 35.$"
