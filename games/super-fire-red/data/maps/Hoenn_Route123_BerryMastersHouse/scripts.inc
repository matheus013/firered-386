Hoenn_Route123_BerryMastersHouse_MapScripts::
	.byte 0

Hoenn_Route123_BerryMastersHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_Route123_BerryMastersHouse_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_Route123_BerryMastersHouse_Items::
	.2byte ITEM_ORAN_BERRY
	.2byte ITEM_SITRUS_BERRY
	.2byte ITEM_PERSIM_BERRY
	.2byte ITEM_LEPPA_BERRY
	.2byte ITEM_LUM_BERRY
	.2byte ITEM_NONE
