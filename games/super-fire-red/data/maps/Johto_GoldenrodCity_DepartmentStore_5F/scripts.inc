Johto_GoldenrodCity_DepartmentStore_5F_MapScripts::
	.byte 0

Johto_GoldenrodCity_DepartmentStore_5F_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_DepartmentStore_5F_Text_Welcome
	waitmessage
	pokemart Johto_GoldenrodCity_DepartmentStore_5F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_DepartmentStore_5F_Items::
	.2byte ITEM_MOOMOO_MILK
	.2byte ITEM_FRESH_WATER
	.2byte ITEM_SODA_POP
	.2byte ITEM_LEMONADE
	.2byte ITEM_NONE

Johto_GoldenrodCity_DepartmentStore_5F_Text_Welcome::
	.string "5F: Drinks\nWhat would you like?$"
