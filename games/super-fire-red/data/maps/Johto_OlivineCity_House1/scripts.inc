Johto_OlivineCity_House1_MapScripts::
	.byte 0

Johto_OlivineCity_House1_Resident::
	lock
	faceplayer
	msgbox Johto_OlivineCity_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_OlivineCity_House1_Read::
	msgbox Johto_OlivineCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_OlivineCity_House1_Text_Tip::
	.string "Bound for CIANWOOD? Sail south\non ROUTE 40, then west on 41.$"

Johto_OlivineCity_House1_Text_Note::
	.string "Sea chart\nThe coast is west of OLIVINE.$"
