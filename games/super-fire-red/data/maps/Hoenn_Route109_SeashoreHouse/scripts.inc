Hoenn_Route109_SeashoreHouse_MapScripts::
	.byte 0

Hoenn_Route109_SeashoreHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_Route109_SeashoreHouse_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_Route109_SeashoreHouse_Items::
	.2byte ITEM_FRESH_WATER
	.2byte ITEM_SODA_POP
	.2byte ITEM_LEMONADE
	.2byte ITEM_NONE
