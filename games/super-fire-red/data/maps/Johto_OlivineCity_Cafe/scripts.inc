Johto_OlivineCity_Cafe_MapScripts::
	.byte 0

Johto_OlivineCity_Cafe_Vendor::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_OlivineCity_Cafe_Text_Offer
	waitmessage
	pokemart Johto_OlivineCity_Cafe_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_OlivineCity_Cafe_Items::
	.2byte ITEM_FRESH_WATER
	.2byte ITEM_SODA_POP
	.2byte ITEM_LEMONADE
	.2byte ITEM_NONE

Johto_OlivineCity_Cafe_Advice::
	msgbox Johto_OlivineCity_Cafe_Text_Advice, MSGBOX_NPC
	end

Johto_OlivineCity_Cafe_Text_Offer::
	.string "Welcome to the OLIVINE CAFé!\nWhat would you like to drink?$"

Johto_OlivineCity_Cafe_Text_Advice::
	.string "I pack LEMONADE for the crossing\nto CIANWOOD. It restores HP.$"
