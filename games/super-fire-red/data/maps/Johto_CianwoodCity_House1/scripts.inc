Johto_CianwoodCity_House1_MapScripts::
	.byte 0

Johto_CianwoodCity_House1_Resident::
	lock
	faceplayer
	msgbox Johto_CianwoodCity_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_CianwoodCity_House1_Read::
	msgbox Johto_CianwoodCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_CianwoodCity_House1_Text_Tip::
	.string "To reach OLIVINE, head east on\nROUTE 41, then north on 40.$"

Johto_CianwoodCity_House1_Text_Note::
	.string "Chart of the crossing\nROUTE 40 hugs the mainland.$"
