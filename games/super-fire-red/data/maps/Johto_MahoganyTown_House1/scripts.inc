Johto_MahoganyTown_House1_MapScripts::
	.byte 0

Johto_MahoganyTown_House1_Resident::
	lock
	faceplayer
	msgbox Johto_MahoganyTown_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_MahoganyTown_House1_Read::
	msgbox Johto_MahoganyTown_House1_Text_Note, MSGBOX_SIGN
	end

Johto_MahoganyTown_House1_Text_Tip::
	.string "The lake is north on ROUTE 43.\nI go there to watch the ripples.$"

Johto_MahoganyTown_House1_Text_Note::
	.string "Road atlas\nROUTE 44 runs east to ICE PATH.$"
