Hoenn_Route104_PrettyPetalFlowerShop_MapScripts::
	.byte 0

Hoenn_Route104_PrettyPetalFlowerShop_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_Route104_PrettyPetalFlowerShop_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_Route104_PrettyPetalFlowerShop_Items::
	.2byte ITEM_CHERI_BERRY
	.2byte ITEM_CHESTO_BERRY
	.2byte ITEM_PECHA_BERRY
	.2byte ITEM_RAWST_BERRY
	.2byte ITEM_ASPEAR_BERRY
	.2byte ITEM_NONE
