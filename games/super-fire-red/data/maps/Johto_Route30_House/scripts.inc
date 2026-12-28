Johto_Route30_House_MapScripts::
	.byte 0

Johto_Route30_House_Resident::
	lock
	faceplayer
	msgbox Johto_Route30_House_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_Route30_House_Read::
	msgbox Johto_Route30_House_Text_Note, MSGBOX_SIGN
	end

Johto_Route30_House_Text_Tip::
	.string "Mr. Pokémon lives farther north.\nHe can check your friendship.$"

Johto_Route30_House_Text_Note::
	.string "A page from a hiking guide.\nTake ROUTE 31 west to VIOLET CITY.$"
