Johto_CherrygroveCity_House2_MapScripts::
	.byte 0

Johto_CherrygroveCity_House2_Resident::
	lock
	faceplayer
	msgbox Johto_CherrygroveCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_CherrygroveCity_House2_Read::
	msgbox Johto_CherrygroveCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_CherrygroveCity_House2_Text_Tip::
	.string "Our POKéMON CENTER has a coach.\nAsk about training your EVs!$"

Johto_CherrygroveCity_House2_Text_Note::
	.string "Training notes\nUp to 252 EVs per stat, 510 total.$"
