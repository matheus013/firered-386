Johto_BlackthornCity_House3_MapScripts::
	.byte 0

Johto_BlackthornCity_House3_Resident::
	lock
	faceplayer
	msgbox Johto_BlackthornCity_House3_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_BlackthornCity_House3_Read::
	msgbox Johto_BlackthornCity_House3_Text_Note, MSGBOX_SIGN
	end

Johto_BlackthornCity_House3_Text_Tip::
	.string "West of town lies ICE PATH.\nI stock up at our MART first.$"

Johto_BlackthornCity_House3_Text_Note::
	.string "Packing list\nFULL HEAL, POTION, REPEL.$"
