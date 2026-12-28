Johto_GoldenrodCity_FlowerShop_MapScripts::
	.byte 0

Johto_GoldenrodCity_FlowerShop_Vendor::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_FlowerShop_Text_Offer
	waitmessage
	pokemart Johto_GoldenrodCity_FlowerShop_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_FlowerShop_Items::
	.2byte ITEM_CHERI_BERRY
	.2byte ITEM_CHESTO_BERRY
	.2byte ITEM_PECHA_BERRY
	.2byte ITEM_RAWST_BERRY
	.2byte ITEM_ASPEAR_BERRY
	.2byte ITEM_PERSIM_BERRY
	.2byte ITEM_NONE

Johto_GoldenrodCity_FlowerShop_Advice::
	msgbox Johto_GoldenrodCity_FlowerShop_Text_Advice, MSGBOX_NPC
	end

Johto_GoldenrodCity_FlowerShop_Text_Offer::
	.string "Fresh from our flower garden!\nWhich BERRY would you like?$"

Johto_GoldenrodCity_FlowerShop_Text_Advice::
	.string "Let a partner hold a CHERI BERRY\nto recover from paralysis.$"
