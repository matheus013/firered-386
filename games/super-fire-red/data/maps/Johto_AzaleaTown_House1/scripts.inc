Johto_AzaleaTown_House1_MapScripts::
	.byte 0

Johto_AzaleaTown_House1_Resident::
	lock
	faceplayer
	msgbox Johto_AzaleaTown_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_AzaleaTown_House1_Read::
	msgbox Johto_AzaleaTown_House1_Text_Note, MSGBOX_SIGN
	end

Johto_AzaleaTown_House1_Text_Tip::
	.string "The west gate leads to ILEX\nFOREST. I pack ANTIDOTEs.$"

Johto_AzaleaTown_House1_Text_Note::
	.string "Trail guide\nHead east for UNION CAVE.$"
