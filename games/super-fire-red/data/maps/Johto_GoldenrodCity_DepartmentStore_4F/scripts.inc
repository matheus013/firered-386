Johto_GoldenrodCity_DepartmentStore_4F_MapScripts::
	.byte 0

Johto_GoldenrodCity_DepartmentStore_4F_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_DepartmentStore_4F_Text_Welcome
	waitmessage
	pokemart Johto_GoldenrodCity_DepartmentStore_4F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_DepartmentStore_4F_Items::
	.2byte ITEM_FIRE_STONE
	.2byte ITEM_WATER_STONE
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_LEAF_STONE
	.2byte ITEM_SUN_STONE
	.2byte ITEM_NONE

Johto_GoldenrodCity_DepartmentStore_4F_Text_Welcome::
	.string "4F: Evolution stones\nWhat do you need?$"
