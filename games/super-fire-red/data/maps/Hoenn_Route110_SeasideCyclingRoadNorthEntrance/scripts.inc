Hoenn_Route110_SeasideCyclingRoadNorthEntrance_MapScripts::
	.byte 0

Hoenn_Route110_SeasideCyclingRoadNorthEntrance_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	msgbox Hoenn_Route110_SeasideCyclingRoadNorthEntrance_Text_Guide, MSGBOX_NPC
	end

Hoenn_Route110_SeasideCyclingRoadNorthEntrance_Text_Guide::
	.string "MAUVILLE is north. For a bike,\ntry the shop northeast of the MART.$"
