Johto_CianwoodCity_House3_MapScripts::
	.byte 0

Johto_CianwoodCity_House3_Resident::
	lock
	faceplayer
	msgbox Johto_CianwoodCity_House3_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_CianwoodCity_House3_Read::
	msgbox Johto_CianwoodCity_House3_Text_Note, MSGBOX_SIGN
	end

Johto_CianwoodCity_House3_Text_Tip::
	.string "The coach at the POKéMON CENTER\ncan help train your team.$"

Johto_CianwoodCity_House3_Text_Note::
	.string "Coach notes\nUse L for zero and R for MAX.$"
