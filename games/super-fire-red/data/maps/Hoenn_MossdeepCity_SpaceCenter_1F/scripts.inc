Hoenn_MossdeepCity_SpaceCenter_1F_MapScripts::
	.byte 0

Meteor_Research::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	checkitem ITEM_AURORA_TICKET
	goto_if_eq VAR_RESULT, TRUE, Meteor_Ready
	goto_if_eq VAR_HOENN_STORY, 16, Meteor_Convoy
	goto_if_lt VAR_HOENN_STORY, 17, Meteor_Wait
	goto_if_lt VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F, 5, Meteor_Pass
	msgbox Meteor_Text_Scan, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Meteor_End
	msgbox Meteor_Text_Landing, MSGBOX_DEFAULT
	giveitem ITEM_AURORA_TICKET, 1
	goto_if_eq VAR_RESULT, FALSE, Meteor_End
Meteor_Ready:
	setflag FLAG_ENABLE_SHIP_BIRTH_ISLAND
	msgbox Meteor_Text_Dock, MSGBOX_DEFAULT
Meteor_End:
	release
	end

Meteor_Wait:
	msgbox Meteor_Text_Wait, MSGBOX_DEFAULT
	goto Meteor_End

Meteor_Convoy:
	msgbox Meteor_Text_Choice, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Meteor_Directions
	msgbox Meteor_Text_Convoy, MSGBOX_DEFAULT
	goto Meteor_End

Meteor_Directions:
	msgbox Meteor_Text_Directions, MSGBOX_DEFAULT
	goto Meteor_End

Meteor_Text_Choice::
	.string "The last ship sent us a call.\pPlay it back? Say NO for\ndirections to the navigator.$"

Meteor_Text_Convoy::
	.string "This is the last ship!\nThree flashes dead ahead!\pLook out! That's the reef.\nWait for TWO flashes!$"

Meteor_Text_Directions::
	.string "Go to the shipyard in\nSLATEPORT.\pThe navigator on 2F can\nwarn the convoy by radio.$"

Meteor_Pass:
	msgbox Meteor_Text_Pass, MSGBOX_DEFAULT
	goto Meteor_End

Meteor_Text_Scan::
	.string "The rescued ship recorded a\nmeteor falling into the sea.\pWill you trace its signal?$"

Meteor_Text_Landing::
	.string "A triangular rock is moving\non BIRTH ISLAND!\pIts pulse matches a specimen\nwe call DEOXYS.$"

Meteor_Text_Dock::
	.string "Show the AURORA TICKET at the\nVERMILION ferry.\pSail to BIRTH ISLAND and follow\nthe moving rock.$"

Meteor_Text_Wait::
	.string "Our scanner needs the ship's\nlog. Check the radio on 2F.$"

Meteor_Text_Pass::
	.string "Help CELIO on ONE ISLAND to\nget the RAINBOW PASS first.$"
