Hoenn_MauvilleCity_BikeShop_MapScripts::
	.byte 0

Hoenn_MauvilleCity_BikeShop_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_set FLAG_GOT_BICYCLE, CeruleanCity_BikeShop_EventScript_Clerk
	checkitem ITEM_BICYCLE
	goto_if_eq VAR_RESULT, TRUE, Hoenn_MauvilleCity_BikeShop_Owned
	checkitem ITEM_BIKE_VOUCHER
	goto_if_eq VAR_RESULT, FALSE, Hoenn_MauvilleCity_BikeShop_Guide
	goto_if_unset FLAG_GOT_BIKE_VOUCHER, Hoenn_MauvilleCity_BikeShop_Guide
	checkitemspace ITEM_BICYCLE
	goto_if_eq VAR_RESULT, TRUE, CeruleanCity_BikeShop_EventScript_Clerk
	lock
	faceplayer
	goto CeruleanCity_BikeShop_EventScript_NoRoomForBicycle

Hoenn_MauvilleCity_BikeShop_Owned::
	lock
	faceplayer
	goto CeruleanCity_BikeShop_EventScript_AlreadyGotBicycle

Hoenn_MauvilleCity_BikeShop_Guide::
	msgbox Hoenn_MauvilleCity_BikeShop_Text_Guide, MSGBOX_NPC
	end

Hoenn_MauvilleCity_BikeShop_Text_Guide::
	.string "Bring a BIKE VOUCHER from the\nfan club in VERMILION CITY.$"
