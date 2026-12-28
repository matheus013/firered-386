Johto_GoldenrodCity_DepartmentStore_3F_MapScripts::
	.byte 0

Johto_GoldenrodCity_DepartmentStore_3F_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_DepartmentStore_3F_Text_Welcome
	waitmessage
	pokemart Johto_GoldenrodCity_DepartmentStore_3F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_DepartmentStore_3F_Items::
	.2byte ITEM_PROTEIN
	.2byte ITEM_IRON
	.2byte ITEM_CARBOS
	.2byte ITEM_CALCIUM
	.2byte ITEM_ZINC
	.2byte ITEM_HP_UP
	.2byte ITEM_NONE

Johto_GoldenrodCity_DepartmentStore_3F_Text_Welcome::
	.string "3F: Vitamins\nWhat do you need?$"
