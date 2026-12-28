Johto_GoldenrodCity_BikeShop_MapScripts::
	.byte 0

Johto_GoldenrodCity_BikeShop_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_GOT_BICYCLE, Johto_GoldenrodCity_BikeShop_Owner
	checkitem ITEM_BICYCLE
	goto_if_eq VAR_RESULT, TRUE, Johto_GoldenrodCity_BikeShop_Owner
	checkitem ITEM_BIKE_VOUCHER
	goto_if_eq VAR_RESULT, FALSE, Johto_GoldenrodCity_BikeShop_NoVoucher
	msgbox Johto_GoldenrodCity_BikeShop_Text_Exchange, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Johto_GoldenrodCity_BikeShop_End
	checkitemspace ITEM_BICYCLE
	goto_if_eq VAR_RESULT, FALSE, EventScript_BagIsFull
	additem ITEM_BICYCLE
	goto_if_eq VAR_RESULT, FALSE, EventScript_BagIsFull
	removeitem ITEM_BIKE_VOUCHER
	setflag FLAG_GOT_BIKE_VOUCHER
	setflag FLAG_GOT_BICYCLE
	msgreceiveditem Johto_GoldenrodCity_BikeShop_Text_Bike, ITEM_BICYCLE, 1, MUS_OBTAIN_KEY_ITEM
Johto_GoldenrodCity_BikeShop_Owner::
	msgbox Johto_GoldenrodCity_BikeShop_Text_Register, MSGBOX_DEFAULT
Johto_GoldenrodCity_BikeShop_End::
	release
	end

Johto_GoldenrodCity_BikeShop_NoVoucher::
	msgbox Johto_GoldenrodCity_BikeShop_Text_Voucher, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_BikeShop_Rider::
	msgbox Johto_GoldenrodCity_BikeShop_Text_Rider, MSGBOX_NPC
	end

Johto_GoldenrodCity_BikeShop_Text_Exchange::
	.string "Trade your BIKE VOUCHER for a\nBICYCLE here in GOLDENROD?$"

Johto_GoldenrodCity_BikeShop_Text_Bike::
	.string "{PLAYER} traded the BIKE VOUCHER\nfor a BICYCLE!$"

Johto_GoldenrodCity_BikeShop_Text_Register::
	.string "Register your BICYCLE in the BAG.\nUse SELECT where riding is allowed.$"

Johto_GoldenrodCity_BikeShop_Text_Voucher::
	.string "For a BIKE VOUCHER, visit the\nFAN CLUB in VERMILION CITY.$"

Johto_GoldenrodCity_BikeShop_Text_Rider::
	.string "A voucher buys just one bike,\nhere or in CERULEAN CITY.$"
