Johto_BlackthornCity_House1_MapScripts::
	.byte 0

Johto_BlackthornCity_House1_Resident::
	lock
	faceplayer
	msgbox Johto_BlackthornCity_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_BlackthornCity_House1_Read::
	msgbox Johto_BlackthornCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_BlackthornCity_House1_Text_Tip::
	.string "I hike south on ROUTE 45, then\nturn west for ROUTE 46.$"

Johto_BlackthornCity_House1_Text_Note::
	.string "Trail map\nROUTE 46 ends at ROUTE 29.$"
