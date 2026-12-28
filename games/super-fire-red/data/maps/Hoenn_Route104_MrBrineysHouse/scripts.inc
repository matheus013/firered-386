Hoenn_Route104_MrBrineysHouse_MapScripts::
	.byte 0

Hoenn_Route104_MrBrineysHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Hoenn_Route104_MrBrineysHouse_Text_Guide, MSGBOX_DEFAULT
	release
	end

Hoenn_Route104_MrBrineysHouse_Text_Guide::
	.string "BRINEY: Surf south on ROUTE 105,\nthen east on 106 for DEWFORD.$"
