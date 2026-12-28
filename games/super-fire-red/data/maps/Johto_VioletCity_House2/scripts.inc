Johto_VioletCity_House2_MapScripts::
	.byte 0

Johto_VioletCity_House2_Resident::
	lock
	faceplayer
	msgbox Johto_VioletCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_VioletCity_House2_Read::
	msgbox Johto_VioletCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_VioletCity_House2_Text_Tip::
	.string "My first stop was DARK CAVE.\nI entered from ROUTE 31.$"

Johto_VioletCity_House2_Text_Note::
	.string "Field notes\nREPEL keeps weaker foes away.$"
