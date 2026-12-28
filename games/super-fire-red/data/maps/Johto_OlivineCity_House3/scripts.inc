Johto_OlivineCity_House3_MapScripts::
	.byte 0

Johto_OlivineCity_House3_Resident::
	lock
	faceplayer
	msgbox Johto_OlivineCity_House3_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_OlivineCity_House3_Read::
	msgbox Johto_OlivineCity_House3_Text_Note, MSGBOX_SIGN
	end

Johto_OlivineCity_House3_Text_Tip::
	.string "I dream of sailing home to KANTO.\nMy ferry leaves from NEW BARK.$"

Johto_OlivineCity_House3_Text_Note::
	.string "A postcard from KANTO\nVERMILION CITY at sunset.$"
