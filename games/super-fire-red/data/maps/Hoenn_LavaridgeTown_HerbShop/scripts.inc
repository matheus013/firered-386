Hoenn_LavaridgeTown_HerbShop_MapScripts::
	.byte 0

Hoenn_LavaridgeTown_HerbShop_Herbalist::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LavaridgeTown_HerbShop_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LavaridgeTown_HerbShop_Items::
	.2byte ITEM_ENERGY_POWDER
	.2byte ITEM_ENERGY_ROOT
	.2byte ITEM_HEAL_POWDER
	.2byte ITEM_REVIVAL_HERB
	.2byte ITEM_NONE

Hoenn_LavaridgeTown_HerbShop_Warning::
	msgbox Hoenn_LavaridgeTown_HerbShop_Text_Warning, MSGBOX_NPC
	end

Hoenn_LavaridgeTown_HerbShop_Text_Warning::
	.string "Bitter herbs lower friendship.\nTry a POTION instead.$"
