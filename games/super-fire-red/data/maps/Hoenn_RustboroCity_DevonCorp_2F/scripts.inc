Hoenn_RustboroCity_DevonCorp_2F_MapScripts::
	.byte 0

Hoenn_RustboroCity_DevonCorp_2F_Friendship::
	lock
	faceplayer
	specialvar VAR_RESULT, GetLeadMonFriendship
	goto_if_ge VAR_RESULT, 6, Hoenn_RustboroCity_DevonCorp_2F_Friendship_BondMax
	goto_if_ge VAR_RESULT, 5, Hoenn_RustboroCity_DevonCorp_2F_Friendship_BondHigh
	goto_if_ge VAR_RESULT, 2, Hoenn_RustboroCity_DevonCorp_2F_Friendship_BondGrowing
Hoenn_RustboroCity_DevonCorp_2F_Friendship_BondLow::
	msgbox Hoenn_RustboroCity_DevonCorp_2F_Text_BondLow, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_2F_Friendship_BondGrowing::
	msgbox Hoenn_RustboroCity_DevonCorp_2F_Text_BondGrowing, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_2F_Friendship_BondHigh::
	msgbox Hoenn_RustboroCity_DevonCorp_2F_Text_BondHigh, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_2F_Friendship_BondMax::
	msgbox Hoenn_RustboroCity_DevonCorp_2F_Text_BondMax, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_2F_Text_BondLow::
	.string "Your lead is still wary.\nTake walks together.$"

Hoenn_RustboroCity_DevonCorp_2F_Text_BondGrowing::
	.string "Your lead is warming to you.\nKeep traveling together.$"

Hoenn_RustboroCity_DevonCorp_2F_Text_BondHigh::
	.string "Your lead is very fond of you.\nYou are almost inseparable!$"

Hoenn_RustboroCity_DevonCorp_2F_Text_BondMax::
	.string "Your lead trusts you completely.\nFriendship is at its peak!$"


Hoenn_RustboroCity_DevonCorp_2F_Effort::
	lock
	faceplayer
	specialvar VAR_RESULT, AreLeadMonEVsMaxedOut
	goto_if_eq VAR_RESULT, TRUE, Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsMax
Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsLow::
	msgbox Hoenn_RustboroCity_DevonCorp_2F_Text_EVsLow, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsMax::
	msgbox Hoenn_RustboroCity_DevonCorp_2F_Text_EVsMax, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_2F_Text_EVsLow::
	.string "Your lead can still train.\nThe ribbon needs 510 EVs.$"

Hoenn_RustboroCity_DevonCorp_2F_Text_EVsMax::
	.string "Your lead has 510 EVs!\nVisit the ribbon desk on 3F.$"

DevonPair_Console::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, DevonPair_Locked
	goto_if_eq VAR_DEVON_PARTNER_TEST, 5, DevonPair_After
	goto_if_eq VAR_DEVON_PARTNER_TEST, 4, DevonPair_Reward
	goto_if_eq VAR_DEVON_PARTNER_TEST, 3, DevonPair_Third
	goto_if_eq VAR_DEVON_PARTNER_TEST, 2, DevonPair_Second
	goto_if_eq VAR_DEVON_PARTNER_TEST, 1, DevonPair_Hint
	msgbox DevonPair_Text_Offer, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, DevonPair_End
DevonPair_Start:
	setvar VAR_DEVON_PARTNER_TEST, 1
DevonPair_Hint:
	msgbox DevonPair_Text_Hint, MSGBOX_DEFAULT
	goto DevonPair_End
DevonPair_Second:
	msgbox DevonPair_Text_Second, MSGBOX_DEFAULT
	goto DevonPair_Reset
DevonPair_Third:
	msgbox DevonPair_Text_Third, MSGBOX_DEFAULT
DevonPair_Reset:
	msgbox DevonPair_Text_Reset, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, DevonPair_Start
	goto DevonPair_End
DevonPair_Reward:
	additem ITEM_RARE_CANDY
	goto_if_eq VAR_RESULT, FALSE, DevonPair_Full
	setvar VAR_DEVON_PARTNER_TEST, 5
	msgbox DevonPair_Text_Done, MSGBOX_DEFAULT
	goto DevonPair_End
DevonPair_Full:
	msgbox DevonPair_Text_Full, MSGBOX_DEFAULT
	goto DevonPair_End
DevonPair_After:
	msgbox DevonPair_Text_After, MSGBOX_DEFAULT
	goto DevonPair_End
DevonPair_Locked:
	msgbox DevonPair_Text_Locked, MSGBOX_DEFAULT
DevonPair_End:
	release
	end

DevonPair_Text_Locked::
	.string "Come back after winning the\nLeague to test our sensors.$"

DevonPair_Text_Offer::
	.string "Test the bottom row of seats\nwith your partner?\pLeave the EGG out of first\nplace and walk together.$"

DevonPair_Text_Hint::
	.string "Sit left, right, then middle.\nEnter the first from the left.\pEnter the next two from the\nright. Your partner must follow!$"

DevonPair_Text_Reset::
	.string "Reset all three sensors?$"

DevonPair_Text_Second::
	.string "Left sensor lit! Approach the\nright seat from its right.$"

DevonPair_Text_Third::
	.string "Two lit! Reach the middle seat\nfrom its right.$"

DevonPair_Text_Full::
	.string "All three lit! Make room for\na RARE CANDY, then return.$"

DevonPair_Text_Done::
	.string "Three perfect signals! Your\npartner earned a RARE CANDY!$"

DevonPair_Text_After::
	.string "The sensors recorded all three\nsteps. Perfect teamwork!$"

Effort_Fallarbor::
	lock
	faceplayer
	specialvar VAR_RESULT, AreLeadMonEVsMaxedOut
	goto_if_ne VAR_RESULT, TRUE, Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsLow
	msgbox Effort_FallarborText, MSGBOX_DEFAULT
	goto Effort_RibbonDesk

Effort_FallarborText::
	.string "Ash and all, 510 EVs!$"

Effort_Slateport::
	lock
	faceplayer
	specialvar VAR_RESULT, AreLeadMonEVsMaxedOut
	goto_if_ne VAR_RESULT, TRUE, Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsLow
	msgbox Effort_SlateportText, MSGBOX_DEFAULT
	goto Effort_RibbonDesk

Effort_SlateportText::
	.string "510 EVs! Next port, RUSTBORO.$"

Effort_Verdanturf::
	lock
	faceplayer
	specialvar VAR_RESULT, AreLeadMonEVsMaxedOut
	goto_if_ne VAR_RESULT, TRUE, Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsLow
	msgbox Effort_VerdanturfText, MSGBOX_DEFAULT
	goto Effort_RibbonDesk

Effort_VerdanturfText::
	.string "That fresh air paid off! 510 EVs!$"

Effort_Sootopolis::
	lock
	faceplayer
	specialvar VAR_RESULT, AreLeadMonEVsMaxedOut
	goto_if_ne VAR_RESULT, TRUE, Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsLow
	msgbox Effort_SootopolisText, MSGBOX_DEFAULT
	goto Effort_RibbonDesk

Effort_SootopolisText::
	.string "Mystery solved! 510 EVs!$"

Effort_Ecruteak::
	lock
	faceplayer
	specialvar VAR_RESULT, AreLeadMonEVsMaxedOut
	goto_if_ne VAR_RESULT, TRUE, Hoenn_RustboroCity_DevonCorp_2F_Effort_EVsLow
	msgbox Effort_EcruteakText, MSGBOX_DEFAULT
	goto Effort_RibbonDesk

Effort_EcruteakText::
	.string "Tower training paid off! 510 EVs!$"

Effort_RibbonDesk::
	msgbox Effort_RibbonDeskText, MSGBOX_DEFAULT
	release
	end

Effort_RibbonDeskText::
	.string "For the ribbon, go to DEVON\nin RUSTBORO CITY, 3F.$"
