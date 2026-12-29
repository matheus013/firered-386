Johto_GoldenrodCity_DepartmentStore_6F_MapScripts::
	.byte 0

Johto_GoldenrodCity_DepartmentStore_6F_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_DepartmentStore_6F_Text_Welcome
	waitmessage
	pokemart Johto_GoldenrodCity_DepartmentStore_6F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_DepartmentStore_6F_Items::
	.2byte ITEM_NET_BALL
	.2byte ITEM_NEST_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_REPEAT_BALL
	.2byte ITEM_NONE

Johto_GoldenrodCity_DepartmentStore_6F_Text_Welcome::
	.string "6F: Special Balls\nWhat would you like?$"
