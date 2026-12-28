Hoenn_LilycoveCity_DepartmentStore_3F_MapScripts::
	.byte 0

Hoenn_LilycoveCity_DepartmentStore_3F_ClerkLeft::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_3F_ClerkLeft_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_3F_ClerkLeft_Items::
	.2byte ITEM_PROTEIN
	.2byte ITEM_CALCIUM
	.2byte ITEM_IRON
	.2byte ITEM_ZINC
	.2byte ITEM_CARBOS
	.2byte ITEM_HP_UP
	.2byte ITEM_NONE
	release
	end

Hoenn_LilycoveCity_DepartmentStore_3F_ClerkRight::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_3F_ClerkRight_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_3F_ClerkRight_Items::
	.2byte ITEM_X_SPEED
	.2byte ITEM_X_SPECIAL
	.2byte ITEM_X_ATTACK
	.2byte ITEM_X_DEFEND
	.2byte ITEM_DIRE_HIT
	.2byte ITEM_GUARD_SPEC
	.2byte ITEM_X_ACCURACY
	.2byte ITEM_NONE
	release
	end
