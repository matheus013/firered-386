Hoenn_RustboroCity_DevonCorp_3F_MapScripts::
	.byte 0

Hoenn_RustboroCity_DevonCorp_3F_Award::
	lock
	faceplayer
	specialvar VAR_RESULT, LeadMonHasEffortRibbon
	goto_if_eq VAR_RESULT, TRUE, Hoenn_RustboroCity_DevonCorp_3F_Award_RibbonOwned
	specialvar VAR_RESULT, AreLeadMonEVsMaxedOut
	goto_if_eq VAR_RESULT, FALSE, Hoenn_RustboroCity_DevonCorp_3F_Award_RibbonLow
	special GiveLeadMonEffortRibbon
Hoenn_RustboroCity_DevonCorp_3F_Award_RibbonGiven::
	msgbox Hoenn_RustboroCity_DevonCorp_3F_Text_RibbonGiven, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_3F_Award_RibbonLow::
	msgbox Hoenn_RustboroCity_DevonCorp_3F_Text_RibbonLow, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_3F_Award_RibbonOwned::
	msgbox Hoenn_RustboroCity_DevonCorp_3F_Text_RibbonOwned, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_3F_Text_RibbonGiven::
	.string "Your lead earned an Effort\nRibbon for all that training!$"

Hoenn_RustboroCity_DevonCorp_3F_Text_RibbonLow::
	.string "Bring a partner with 510 EVs\nat the front of your party.$"

Hoenn_RustboroCity_DevonCorp_3F_Text_RibbonOwned::
	.string "I recognize that Effort Ribbon!\nYour lead already has one.$"
