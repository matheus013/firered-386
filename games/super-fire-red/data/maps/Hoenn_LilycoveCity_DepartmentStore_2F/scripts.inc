Hoenn_LilycoveCity_DepartmentStore_2F_MapScripts::
	.byte 0

Hoenn_LilycoveCity_DepartmentStore_2F_ClerkLeft::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_2F_ClerkLeft_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_2F_ClerkLeft_Items::
	.2byte ITEM_POKE_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_FLUFFY_TAIL
	.2byte ITEM_NONE
	release
	end

Hoenn_LilycoveCity_DepartmentStore_2F_ClerkRight::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_LilycoveCity_DepartmentStore_2F_ClerkRight_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_LilycoveCity_DepartmentStore_2F_ClerkRight_Items::
	.2byte ITEM_POTION
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_REPEL
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_WAVE_MAIL
	.2byte ITEM_MECH_MAIL
	.2byte ITEM_NONE
	release
	end
