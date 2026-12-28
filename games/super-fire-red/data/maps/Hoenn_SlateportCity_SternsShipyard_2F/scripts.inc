Hoenn_SlateportCity_SternsShipyard_2F_MapScripts::
	.byte 0

Hoenn_SlateportCity_SternsShipyard_2F_Navigator::
	goto_if_eq VAR_HOENN_STORY, 6, Hoenn_Beacon_Check
	msgbox Hoenn_SlateportCity_SternsShipyard_2F_Text_Navigator, MSGBOX_NPC
	end

Hoenn_SlateportCity_SternsShipyard_2F_Pilot::
	msgbox Hoenn_SlateportCity_SternsShipyard_2F_Text_Pilot, MSGBOX_NPC
	end

Hoenn_SlateportCity_SternsShipyard_2F_Text_Navigator::
	.string "SEAFLOOR CAVERN is below\nROUTE 128. Dive to find it.$"

Hoenn_SlateportCity_SternsShipyard_2F_Text_Pilot::
	.string "Heading for SOOTOPOLIS?\nDive at the ring on ROUTE 126.$"

Hoenn_Beacon_Check::
	lock
	faceplayer
	msgbox Hoenn_Beacon_Text_Check, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Hoenn_Beacon_Retry
	additem ITEM_DIVE_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Beacon_Full
	setvar VAR_HOENN_STORY, 7
	msgbox Hoenn_Beacon_Text_Clear, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Retry::
	msgbox Hoenn_Beacon_Text_Retry, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Full::
	msgbox Hoenn_Beacon_Text_Full, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Text_Check::
	.string "I see three flashes. Should I\nguide the ships that way?$"

Hoenn_Beacon_Text_Clear::
	.string "We followed the double flash!\nAll ships are safe.\pTake these 3 DIVE BALLS for\nsaving our crews!$"

Hoenn_Beacon_Text_Retry::
	.string "But that leads to the rocks!\nCheck with our engineer on 1F.$"

Hoenn_Beacon_Text_Full::
	.string "Make room for 3 DIVE BALLS.\nThen confirm the signal again.$"
