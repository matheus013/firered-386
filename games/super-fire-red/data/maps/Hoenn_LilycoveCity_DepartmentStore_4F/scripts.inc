Hoenn_LilycoveCity_DepartmentStore_4F_MapScripts::
	.byte 0

Hoenn_LilycoveCity_DepartmentStore_4F_ClerkLeft::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_4F_ClerkLeft_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_4F_ClerkLeft_Items::
	.2byte ITEM_TM38_FIRE_BLAST
	.2byte ITEM_TM25_THUNDER
	.2byte ITEM_TM14_BLIZZARD
	.2byte ITEM_TM15_HYPER_BEAM
	.2byte ITEM_NONE
	release
	end

Hoenn_LilycoveCity_DepartmentStore_4F_ClerkRight::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_4F_ClerkRight_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_4F_ClerkRight_Items::
	.2byte ITEM_TM17_PROTECT
	.2byte ITEM_TM20_SAFEGUARD
	.2byte ITEM_TM33_REFLECT
	.2byte ITEM_TM16_LIGHT_SCREEN
	.2byte ITEM_NONE
	release
	end
