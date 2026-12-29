Hoenn_NewMauville_Inside_MapScripts::
	.byte 0

@ VAR_0x40CC tracks the optional distress call. Only a successful payout ends it.
SeaSignal_Power::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x40CC, 0, SeaSignal_Start
	goto_if_ne VAR_0x40CC, 5, SeaSignal_Hint
	checkitemspace ITEM_DIVE_BALL, 5
	goto_if_eq VAR_RESULT, FALSE, SeaSignal_NoSpace
	msgbox SeaSignal_RewardMsg, MSGBOX_DEFAULT
	giveitem ITEM_DIVE_BALL, 5
	goto_if_eq VAR_RESULT, FALSE, SeaSignal_NoSpace
	setvar VAR_0x40CC, 6
	goto SeaSignal_End

SeaSignal_NoSpace:
	msgbox SeaSignal_NoSpaceMsg, MSGBOX_DEFAULT
	goto SeaSignal_End

SeaSignal_Start:
	setvar VAR_0x40CC, 1
	msgbox SeaSignal_BriefMsg, MSGBOX_DEFAULT
	goto SeaSignal_End

SeaSignal_Hint::
	goto_if_eq VAR_0x40CC, 0, SeaSignal_EarlyHint
	goto_if_eq VAR_0x40CC, 1, SeaSignal_OneHint
	goto_if_eq VAR_0x40CC, 2, SeaSignal_TwoHint
	goto_if_eq VAR_0x40CC, 3, SeaSignal_ThreeHint
	goto_if_eq VAR_0x40CC, 4, SeaSignal_FourHint
	goto_if_eq VAR_0x40CC, 5, SeaSignal_FiveHint
SeaSignal_DoneHint:
	msgbox SeaSignal_DoneMsg, MSGBOX_DEFAULT
	goto SeaSignal_End
SeaSignal_FiveHint:
	msgbox SeaSignal_FiveMsg, MSGBOX_DEFAULT
	goto SeaSignal_End
SeaSignal_FourHint:
	msgbox SeaSignal_FourMsg, MSGBOX_DEFAULT
	goto SeaSignal_End
SeaSignal_ThreeHint:
	msgbox SeaSignal_ThreeMsg, MSGBOX_DEFAULT
	goto SeaSignal_End
SeaSignal_TwoHint:
	msgbox SeaSignal_TwoMsg, MSGBOX_DEFAULT
	goto SeaSignal_End
SeaSignal_OneHint:
	msgbox SeaSignal_OneMsg, MSGBOX_DEFAULT
	goto SeaSignal_End
SeaSignal_EarlyHint:
	msgbox SeaSignal_EarlyMsg, MSGBOX_DEFAULT
	goto SeaSignal_End

SeaSignal_End::
	release
	end

SeaSignal_BriefMsg::
	.string "A lost ship is calling for help!\nCheck its cabin on ROUTE 108.$"

SeaSignal_WreckMsg::
	.string "The captain logged a distress\ncall from a broken relay.$"

SeaSignal_ShoalMsg::
	.string "I can hear three short pulses.\nThe fourth never comes.$"

SeaSignal_TerraMsg::
	.string "A buried wire is carrying noise\nfrom the seafloor!$"

SeaSignal_MarineMsg::
	.string "Found it! The tide shorted a\ncable. I sealed the break.$"

SeaSignal_RewardMsg::
	.string "The false calls have stopped.\nThe rescue crews can rest!$"

SeaSignal_DoneMsg::
	.string "Our channel is clear. Only real\ndistress calls reach us now.$"

SeaSignal_NoSpaceMsg::
	.string "Make room for five DIVE BALLS.\nI will keep them safe.$"

SeaSignal_EarlyMsg::
	.string "Tell the engineer inside NEW\nMAUVILLE on ROUTE 110.$"

SeaSignal_OneMsg::
	.string "The wreck on ROUTE 108. Look\nin the cabin on deck.$"

SeaSignal_TwoMsg::
	.string "Find a listener in SHOAL CAVE,\nROUTE 125. Either tide will do.$"

SeaSignal_ThreeMsg::
	.string "The wire runs into TERRA CAVE.\nCheck the back room on ROUTE 113.$"

SeaSignal_FourMsg::
	.string "Dive on ROUTE 127. Follow the\ncable to the end of MARINE CAVE.$"

SeaSignal_FiveMsg::
	.string "Report the repair to the NEW\nMAUVILLE engineer on ROUTE 110.$"
