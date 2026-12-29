Johto_GoldenrodCity_DepartmentStore_6F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, GoldenrodFloor6_Load
	.byte 0

GoldenrodFloor6_Load:
	setmetatile 6, 2, 0x28a, 0
	end

Johto_GoldenrodCity_DepartmentStore_6F_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_DepartmentStore_6F_Text_Welcome
	waitmessage
	pokemart Johto_GoldenrodCity_DepartmentStore_6F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_DepartmentStore_6F_Items::
	.2byte ITEM_NET_BALL
	.2byte ITEM_NEST_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_REPEAT_BALL
	.2byte ITEM_NONE

Johto_GoldenrodCity_DepartmentStore_6F_Text_Welcome::
	.string "6F: Special Balls\nWhat would you like?$"

@ Field notes 101
DispatchDesk::
	goto_if_eq VAR_0x40D3, 1, TrailReport
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_lt VAR_JOHTO_STORY, 4, DispatchDesk0
	goto_if_lt VAR_HOENN_STORY, 19, DispatchDesk1
	goto_if_lt VAR_REGIONAL_REPORTS, 4, DispatchDesk2
	goto_if_lt VAR_0x40CB, 5, DispatchDesk3
	goto_if_lt VAR_0x40E3, 4, DispatchDesk4
	goto_if_lt VAR_0x40CC, 6, DispatchDesk5
	goto_if_lt VAR_0x40D1, 3, DispatchDesk6
	goto DispatchDeskFinal

DispatchDesk0::
	msgbox DispatchDesk0Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchDesk0Msg::
	.string "Beat SILVER and eight leaders.\nThen win at INDIGO PLATEAU.$"

DispatchDesk1::
	msgbox DispatchDesk1Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchDesk1Msg::
	.string "Finish the convoy and LEAGUE.\nSign in, then go on air at 5F.$"

DispatchDesk2::
	msgbox DispatchDesk2Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchDesk2Msg::
	.string "Take both lab reports back to\nthe Hall in EVER GRANDE.$"

DispatchDesk3::
	msgbox DispatchDesk3Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchDesk3Msg::
	.string "Meet the port crew in OLIVINE.\nCheck the lighthouse first.$"

DispatchDesk4::
	msgbox DispatchDesk4Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchDesk4Msg::
	.string "Find STEVEN in METEOR FALLS.\nFollow the trail of ash.$"

DispatchDesk5::
	msgbox DispatchDesk5Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchDesk5Msg::
	.string "Visit NEW MAUVILLE off ROUTE 110.\nTrace the distress signal.$"

DispatchDesk6::
	msgbox DispatchDesk6Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchDesk6Msg::
	.string "Dive on ROUTE 134. Talk to the\nresearcher inside the cave.$"
DispatchDeskFinal::
	goto_if_eq VAR_0x40D2, 1, DispatchReplay
	additem ITEM_RARE_CANDY, 3
	goto_if_eq VAR_RESULT, FALSE, DispatchFull
	setvar VAR_0x40D2, 1
	msgbox DispatchPrize, MSGBOX_DEFAULT
	goto DispatchReplay

DispatchPrize::
	.string "Your notes are on the air!\nThe crew sent 3 RARE CANDIES.$"
DispatchFull::
	msgbox DispatchFullMsg, MSGBOX_DEFAULT
	releaseall
	end

DispatchFullMsg::
	.string "Make room for 3 RARE CANDIES.\nYour notes are safe with me.$"
DispatchReplay::
	msgbox DispatchReplayMsg, MSGBOX_DEFAULT
	releaseall
	end

DispatchReplayMsg::
	.string "OLIVINE boats are back. The\nfalse calls have stopped.\pSTEVEN tracked the ash trail.\nThree stones sang at sea.\pTwo regions heard your story.\nThis is GOLDENROD signing off.$"
DispatchTravel::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_lt VAR_HOENN_STORY, 4, DispatchTravel0
	goto_if_lt VAR_HOENN_STORY, 6, DispatchTravel1
	goto_if_lt VAR_HOENN_STORY, 10, DispatchTravel2
	goto_if_lt VAR_HOENN_STORY, 11, DispatchTravel3
	goto_if_lt VAR_HOENN_STORY, 15, DispatchTravel4
	goto_if_lt VAR_HOENN_STORY, 17, DispatchTravel5
	goto_if_lt VAR_HOENN_STORY, 18, DispatchTravel6
	goto_if_lt VAR_HOENN_STORY, 19, DispatchTravel7
	goto DispatchTravelFinal

DispatchTravel0::
	msgbox DispatchTravel0Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel0Msg::
	.string "Help BIRCH on ROUTE 101, then\nvisit MAY at home.$"

DispatchTravel1::
	msgbox DispatchTravel1Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel1Msg::
	.string "Visit DEVON in RUSTBORO. Speak\nto reception and the engineer.$"

DispatchTravel2::
	msgbox DispatchTravel2Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel2Msg::
	.string "Check the signal in SLATEPORT.\nFollow the trail to MT. CHIMNEY.$"

DispatchTravel3::
	msgbox DispatchTravel3Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel3Msg::
	.string "Check the valve in room nine\nof SEAFLOOR CAVERN.$"

DispatchTravel4::
	msgbox DispatchTravel4Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel4Msg::
	.string "Check both hideouts. MAGMA first,\nthen AQUA, on each pass.$"

DispatchTravel5::
	msgbox DispatchTravel5Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel5Msg::
	.string "Check SKY PILLAR and MOSSDEEP.\nHelp the SLATEPORT convoy.$"

DispatchTravel6::
	msgbox DispatchTravel6Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel6Msg::
	.string "Win eight badges and the LEAGUE.\nSign the book in EVER GRANDE.$"

DispatchTravel7::
	msgbox DispatchTravel7Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchTravel7Msg::
	.string "Visit the radio studio on 5F\nin GOLDENROD.$"
DispatchTravelFinal::
	goto_if_eq VAR_0x40D2, 1, DispatchReplay
	goto DispatchNext
DispatchNext::
	msgbox DispatchNextMsg, MSGBOX_DEFAULT
	releaseall
	end

DispatchNextMsg::
	.string "The reporter needs your notes.\nGOLDENROD department store, 6F.$"
TrailReport::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	setvar VAR_0x40D3, 2
	goto TrailStory
TrailStory::
	msgbox TrailStoryMsg, MSGBOX_DEFAULT
	releaseall
	end

TrailStoryMsg::
	.string "Live from MT. SILVER: the snow\nteam is safe. Ring that bell!$"
