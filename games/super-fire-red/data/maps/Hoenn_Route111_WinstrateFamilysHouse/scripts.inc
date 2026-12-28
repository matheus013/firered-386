Hoenn_Route111_WinstrateFamilysHouse_MapScripts::
	.byte 0

Hoenn_Route111_WinstrateFamilysHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	msgbox Hoenn_Route111_WinstrateFamilysHouse_Text_Guide, MSGBOX_NPC
	end

Hoenn_Route111_WinstrateFamilysHouse_Text_Guide::
	.string "We train together. After a win,\ncheck your team at the Center.$"
