Johto_GoldenrodCity_House3_MapScripts::
	.byte 0

Johto_GoldenrodCity_House3_Resident::
	lock
	faceplayer
	msgbox Johto_GoldenrodCity_House3_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_House3_Read::
	msgbox Johto_GoldenrodCity_House3_Text_Note, MSGBOX_SIGN
	end

Johto_GoldenrodCity_House3_Text_Tip::
	.string "My first partner knows PROTECT.\nIt helps in double battles!$"

Johto_GoldenrodCity_House3_Text_Note::
	.string "Battle lesson\nPROTECT can block allied moves.$"
