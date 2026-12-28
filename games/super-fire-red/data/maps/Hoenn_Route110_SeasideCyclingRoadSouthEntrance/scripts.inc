Hoenn_Route110_SeasideCyclingRoadSouthEntrance_MapScripts::
	.byte 0

Hoenn_Route110_SeasideCyclingRoadSouthEntrance_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	msgbox Hoenn_Route110_SeasideCyclingRoadSouthEntrance_Text_Guide, MSGBOX_NPC
	end

Hoenn_Route110_SeasideCyclingRoadSouthEntrance_Text_Guide::
	.string "Head south to SLATEPORT.\nThe harbor is in the northeast.$"
