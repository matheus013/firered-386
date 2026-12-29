Johto_EcruteakCity_House1_MapScripts::
	.byte 0

Johto_EcruteakCity_House1_Resident::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_0x40FB, 0, EcruteakSailor_Route
	goto_if_eq VAR_0x40F8, 0, EcruteakSailor_Dark
	goto_if_eq VAR_0x40F8, 1, EcruteakSailor_Herbs
	goto_if_eq VAR_0x40F8, 2, EcruteakSailor_Return
	msgbox EcruteakSailor_Text_Home, MSGBOX_DEFAULT
	giveitem ITEM_THUNDER_STONE
	goto_if_eq VAR_RESULT, FALSE, EcruteakSailor_End
	setvar VAR_0x40FB, 1
	goto EcruteakSailor_End

EcruteakSailor_Dark::
	msgbox EcruteakSailor_Text_Dark, MSGBOX_DEFAULT
	goto EcruteakSailor_End

EcruteakSailor_Herbs::
	msgbox EcruteakSailor_Text_Herbs, MSGBOX_DEFAULT
	goto EcruteakSailor_End

EcruteakSailor_Return::
	msgbox EcruteakSailor_Text_Return, MSGBOX_DEFAULT
	goto EcruteakSailor_End

EcruteakSailor_Route::
	msgbox Johto_EcruteakCity_House1_Text_Tip, MSGBOX_DEFAULT
EcruteakSailor_End::
	release
	end

Johto_EcruteakCity_House1_Read::
	msgbox Johto_EcruteakCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_EcruteakCity_House1_Text_Tip::
	.string "I walked to OLIVINE by taking\nROUTE 38 west, then 39 south.$"

Johto_EcruteakCity_House1_Text_Note::
	.string "Travel log\nROUTE 42 leads to MAHOGANY.$"

EcruteakSailor_Text_Dark::
	.string "My son's ship is overdue.\nThe light at OLIVINE is out!\pGo west on ROUTE 38, then south\non 39. Check the lighthouse on\l3F, please.$"

EcruteakSailor_Text_Herbs::
	.string "AMPHAROS is ill? Sail west\nfrom ROUTE 41 to CIANWOOD.\pThe herbalist lives northeast\nof the GYM.$"

EcruteakSailor_Text_Return::
	.string "You found the medicine!\nTake it to the lighthouse on\l3F in OLIVINE.$"

EcruteakSailor_Text_Home::
	.string "My boy is home! AMPHAROS lit\nthe way through the rain.\pHe brought this stone ashore.\nHe wanted you to have it!$"
