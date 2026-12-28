Johto_CianwoodCity_House2_MapScripts::
	.byte 0

Johto_CianwoodCity_House2_Resident::
	lock
	faceplayer
	msgbox Johto_CianwoodCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_CianwoodCity_House2_Read::
	msgbox Johto_CianwoodCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_CianwoodCity_House2_Text_Tip::
	.string "The shop sells FULL HEAL.\nIt cures poison but restores no HP.$"

Johto_CianwoodCity_House2_Text_Note::
	.string "A faded label\nPOTION restores HP.$"
