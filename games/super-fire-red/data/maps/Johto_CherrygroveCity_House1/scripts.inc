Johto_CherrygroveCity_House1_MapScripts::
	.byte 0

Johto_CherrygroveCity_House1_Resident::
	lock
	faceplayer
	msgbox Johto_CherrygroveCity_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_CherrygroveCity_House1_Read::
	msgbox Johto_CherrygroveCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_CherrygroveCity_House1_Text_Tip::
	.string "The pier in NEW BARK TOWN has a\nferry back to VERMILION CITY.$"

Johto_CherrygroveCity_House1_Text_Note::
	.string "A worn road map.\nROUTE 29 runs east to NEW BARK.$"
