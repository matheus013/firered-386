Johto_GoldenrodCity_DepartmentStore_2F_MapScripts::
	.byte 0

Johto_GoldenrodCity_DepartmentStore_2F_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Johto_GoldenrodCity_DepartmentStore_2F_Text_Welcome
	waitmessage
	pokemart Johto_GoldenrodCity_DepartmentStore_2F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Johto_GoldenrodCity_DepartmentStore_2F_Items::
	.2byte ITEM_X_ATTACK
	.2byte ITEM_X_DEFEND
	.2byte ITEM_X_SPEED
	.2byte ITEM_X_ACCURACY
	.2byte ITEM_X_SPECIAL
	.2byte ITEM_DIRE_HIT
	.2byte ITEM_GUARD_SPEC
	.2byte ITEM_NONE

Johto_GoldenrodCity_DepartmentStore_2F_Text_Welcome::
	.string "2F: Battle items\nWhat do you need?$"

GoldenrodLift_Select::
	lockall
	message GoldenrodLift_Text_Directory
	waitmessage
	multichoice 0, 0, MULTICHOICE_DEPT_STORE_ELEVATOR, FALSE
	closemessage
	switch VAR_RESULT
	case 0, GoldenrodLift_To5F
	case 1, GoldenrodLift_To4F
	case 2, GoldenrodLift_To3F
	case 3, GoldenrodLift_To2F
	case 4, GoldenrodLift_To1F
	releaseall
	end

GoldenrodLift_To1F::
	warp MAP_JOHTO_GOLDENROD_CITY_MART, 5, 3
	waitstate
	releaseall
	end

GoldenrodLift_To2F::
	warp MAP_JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_2F, 6, 2
	waitstate
	releaseall
	end

GoldenrodLift_To3F::
	warp MAP_JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_3F, 6, 2
	waitstate
	releaseall
	end

GoldenrodLift_To4F::
	warp MAP_JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_4F, 6, 2
	waitstate
	releaseall
	end

GoldenrodLift_To5F::
	warp MAP_JOHTO_GOLDENROD_CITY_DEPARTMENT_STORE_5F, 6, 2
	waitstate
	releaseall
	end

GoldenrodLift_Text_Directory::
	.string "2F Battle items   3F Vitamins\n4F Stones   5F Drinks$"
