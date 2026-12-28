Johto_GoldenrodCity_Underground_MapScripts::
	.byte 0

Johto_GoldenrodCity_Underground_Herbs::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_Underground_Text_Herbs
	waitmessage
	pokemart Johto_GoldenrodCity_Underground_Stock
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_Underground_Stock::
	.2byte ITEM_ENERGY_POWDER
	.2byte ITEM_ENERGY_ROOT
	.2byte ITEM_HEAL_POWDER
	.2byte ITEM_REVIVAL_HERB
	.2byte ITEM_NONE

Johto_GoldenrodCity_Underground_Friendship::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	specialvar VAR_RESULT, GetLeadMonFriendship
	switch VAR_RESULT
	case 0, Johto_GoldenrodCity_Underground_Bond0
	case 1, Johto_GoldenrodCity_Underground_Bond1
	case 2, Johto_GoldenrodCity_Underground_Bond2
	case 3, Johto_GoldenrodCity_Underground_Bond3
	case 4, Johto_GoldenrodCity_Underground_Bond4
	case 5, Johto_GoldenrodCity_Underground_Bond5
	case 6, Johto_GoldenrodCity_Underground_Bond6
	release
	end

Johto_GoldenrodCity_Underground_Bond0::
	msgbox Johto_GoldenrodCity_Underground_Text_Bond0, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Underground_Bond1::
	msgbox Johto_GoldenrodCity_Underground_Text_Bond1, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Underground_Bond2::
	msgbox Johto_GoldenrodCity_Underground_Text_Bond2, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Underground_Bond3::
	msgbox Johto_GoldenrodCity_Underground_Text_Bond3, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Underground_Bond4::
	msgbox Johto_GoldenrodCity_Underground_Text_Bond4, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Underground_Bond5::
	msgbox Johto_GoldenrodCity_Underground_Text_Bond5, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Underground_Bond6::
	msgbox Johto_GoldenrodCity_Underground_Text_Bond6, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Underground_Text_Herbs::
	.string "Bitter herbs can lower friendship.\nWhat would you like?$"

Johto_GoldenrodCity_Underground_Text_Bond0::
	.string "Your lead POKéMON is upset.\nTry taking it for a walk.$"

Johto_GoldenrodCity_Underground_Text_Bond1::
	.string "Your lead POKéMON looks wary.\nKeep it safe in battle.$"

Johto_GoldenrodCity_Underground_Text_Bond2::
	.string "Your lead POKéMON is starting\nto feel at home with you.$"

Johto_GoldenrodCity_Underground_Text_Bond3::
	.string "Your lead POKéMON likes you.\nKeep traveling together!$"

Johto_GoldenrodCity_Underground_Text_Bond4::
	.string "Your lead POKéMON trusts you.\nYou make a fine team.$"

Johto_GoldenrodCity_Underground_Text_Bond5::
	.string "Your lead POKéMON loves being\nwith you. You are close friends!$"

Johto_GoldenrodCity_Underground_Text_Bond6::
	.string "Your lead POKéMON could not\nlove you more. Best friends!$"
