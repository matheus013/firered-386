Johto_VioletCity_House1_MapScripts::
	.byte 0

Johto_VioletCity_House1_Resident::
	lock
	faceplayer
	msgbox Johto_VioletCity_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_VioletCity_House1_Read::
	msgbox Johto_VioletCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_VioletCity_House1_Text_Tip::
	.string "I rest on ROUTE 32. There is a\nPOKéMON CENTER south of here.$"

Johto_VioletCity_House1_Text_Note::
	.string "Road sign sketch\nWest to ROUTE 36, east to 31.$"
