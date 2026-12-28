Johto_GoldenrodCity_RadioTower_5F_MapScripts::
	.byte 0

JohtoRelay_Host::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_0x402D, 2, JohtoRelay_Static
	goto_if_ge VAR_0x402D, 3, JohtoRelay_Air
	msgbox JohtoRelay_Text_Thanks, MSGBOX_DEFAULT
	giveitem ITEM_NUGGET
	goto_if_eq VAR_RESULT, FALSE, JohtoRelay_Full
	setvar VAR_0x402D, 3
	release
	end

JohtoRelay_Static::
	msgbox JohtoRelay_Text_Static, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Full::
	msgbox JohtoRelay_Text_Full, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Air::
	msgbox JohtoRelay_Text_Air, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Text_Static::
	.string "Static from MAHOGANY! Check\nunder the shop there.$"

JohtoRelay_Text_Thanks::
	.string "We can broadcast again!\nThis is for you.$"

JohtoRelay_Text_Full::
	.string "Make room in your BAG and\ncome back for your gift.$"

JohtoRelay_Text_Air::
	.string "Live from GOLDENROD, this\nsong is for MAHOGANY!$"
