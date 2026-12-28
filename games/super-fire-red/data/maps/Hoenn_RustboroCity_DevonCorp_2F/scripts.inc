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
