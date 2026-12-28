Hoenn_LilycoveCity_DepartmentStore_5F_MapScripts::
	.byte 0

Hoenn_LilycoveCity_DepartmentStore_5F_ClerkFarLeft::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_5F_ClerkFarLeft_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_5F_ClerkFarLeft_Items::
	.2byte ITEM_ORANGE_MAIL
	.2byte ITEM_WOOD_MAIL
	.2byte ITEM_TROPIC_MAIL
	.2byte ITEM_NONE
	release
	end

Hoenn_LilycoveCity_DepartmentStore_5F_ClerkMidLeft::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_5F_ClerkMidLeft_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_5F_ClerkMidLeft_Items::
	.2byte ITEM_GLITTER_MAIL
	.2byte ITEM_BEAD_MAIL
	.2byte ITEM_FAB_MAIL
	.2byte ITEM_NONE
	release
	end

Hoenn_LilycoveCity_DepartmentStore_5F_ClerkMidRight::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_5F_ClerkMidRight_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_5F_ClerkMidRight_Items::
	.2byte ITEM_HARBOR_MAIL
	.2byte ITEM_WAVE_MAIL
	.2byte ITEM_DREAM_MAIL
	.2byte ITEM_NONE
	release
	end

Hoenn_LilycoveCity_DepartmentStore_5F_ClerkFarRight::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_5F_ClerkFarRight_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_5F_ClerkFarRight_Items::
	.2byte ITEM_RETRO_MAIL
	.2byte ITEM_MECH_MAIL
	.2byte ITEM_SHADOW_MAIL
	.2byte ITEM_NONE
	release
	end
