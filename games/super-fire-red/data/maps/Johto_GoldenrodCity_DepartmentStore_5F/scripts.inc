Johto_GoldenrodCity_DepartmentStore_5F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, GoldenrodFloor5_Load
	.byte 0

GoldenrodFloor5_Load:
	setmetatile 6, 2, 0x293, 0
	end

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
