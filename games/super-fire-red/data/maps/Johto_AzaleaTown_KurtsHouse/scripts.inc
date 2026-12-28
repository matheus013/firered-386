Johto_AzaleaTown_KurtsHouse_MapScripts::
	.byte 0

Johto_AzaleaTown_KurtsHouse_Vendor::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_AzaleaTown_KurtsHouse_Text_Offer
	waitmessage
	pokemart Johto_AzaleaTown_KurtsHouse_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_AzaleaTown_KurtsHouse_Items::
	.2byte ITEM_NET_BALL
	.2byte ITEM_NEST_BALL
	.2byte ITEM_REPEAT_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_LUXURY_BALL
	.2byte ITEM_NONE

Johto_AzaleaTown_KurtsHouse_Advice::
	msgbox Johto_AzaleaTown_KurtsHouse_Text_Advice, MSGBOX_NPC
	end

Johto_AzaleaTown_KurtsHouse_Text_Offer::
	.string "KURT: Every BALL has a purpose.\nWhich one do you need?$"

Johto_AzaleaTown_KurtsHouse_Text_Advice::
	.string "NET BALLS work well on Water\nand Bug types. Grandpa taught me!$"
