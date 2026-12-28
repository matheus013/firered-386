Johto_EcruteakCity_House2_MapScripts::
	.byte 0

Johto_EcruteakCity_House2_Resident::
	lock
	faceplayer
	msgbox Johto_EcruteakCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_EcruteakCity_House2_Read::
	msgbox Johto_EcruteakCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_EcruteakCity_House2_Text_Tip::
	.string "Take ROUTE 37 south and turn\neast on 36 for VIOLET CITY.$"

Johto_EcruteakCity_House2_Text_Note::
	.string "An old battle chart\nNormal moves miss Ghosts.$"
