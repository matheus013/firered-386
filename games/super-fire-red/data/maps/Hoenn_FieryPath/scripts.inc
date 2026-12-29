Hoenn_FieryPath_MapScripts::
	.byte 0

FieryResearch::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_HOENN_FIERY_RESEARCH, FieryResearch_After
	goto_if_lt VAR_HOENN_STORY, 10, FieryResearch_Before
	msgbox FieryResearch_Text_Stone, MSGBOX_DEFAULT
	giveitem ITEM_FIRE_STONE
	goto_if_eq VAR_RESULT, FALSE, FieryResearch_End
	setflag FLAG_HOENN_FIERY_RESEARCH
FieryResearch_End::
	release
	end

FieryResearch_Before::
	msgbox FieryResearch_Text_Heat, MSGBOX_DEFAULT
	goto FieryResearch_End

FieryResearch_After::
	msgbox FieryResearch_Text_Exit, MSGBOX_DEFAULT
	goto FieryResearch_End

FieryResearch_Text_Heat::
	.string "The vents are getting hotter!\nTake the cable car on ROUTE 112\lto check MT. CHIMNEY.$"

FieryResearch_Text_Stone::
	.string "Since you helped at MT. CHIMNEY,\nthe vents have cooled.\pI found a FIRE STONE in the ash.\nIt's yours!$"

FieryResearch_Text_Exit::
	.string "My readings are normal again.\nFollow the tunnel north to the\lother end of ROUTE 112.$"
