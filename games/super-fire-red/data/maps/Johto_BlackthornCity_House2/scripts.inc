Johto_BlackthornCity_House2_MapScripts::
	.byte 0

Johto_BlackthornCity_House2_Resident::
	lock
	faceplayer
	msgbox Johto_BlackthornCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_BlackthornCity_House2_Read::
	msgbox Johto_BlackthornCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_BlackthornCity_House2_Text_Tip::
	.string "I use Fairy moves when I face\na Dragon. My brother prefers Ice.$"

Johto_BlackthornCity_House2_Text_Note::
	.string "Type notes\nDragons resist Fire and Water.$"
