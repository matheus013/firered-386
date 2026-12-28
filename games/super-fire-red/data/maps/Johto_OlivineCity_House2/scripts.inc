Johto_OlivineCity_House2_MapScripts::
	.byte 0

Johto_OlivineCity_House2_Resident::
	lock
	faceplayer
	msgbox Johto_OlivineCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_OlivineCity_House2_Read::
	msgbox Johto_OlivineCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_OlivineCity_House2_Text_Tip::
	.string "I bring SUPER REPELS for the\ncrossing. The MART sells them.$"

Johto_OlivineCity_House2_Text_Note::
	.string "Shopping list\nSUPER REPEL and FULL HEAL.$"
