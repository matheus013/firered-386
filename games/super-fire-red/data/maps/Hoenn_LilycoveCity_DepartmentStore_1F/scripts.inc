Hoenn_LilycoveCity_DepartmentStore_1F_MapScripts::
	.byte 0

LilycoveLift_Select::
	lockall
	multichoice 0, 0, MULTICHOICE_DEPT_STORE_ELEVATOR, FALSE
	switch VAR_RESULT
	case 0, LilycoveLift_To5F
	case 1, LilycoveLift_To4F
	case 2, LilycoveLift_To3F
	case 3, LilycoveLift_To2F
	case 4, LilycoveLift_To1F
	releaseall
	end

LilycoveLift_To1F::
	warp MAP_HOENN_LILYCOVE_CITY_DEPARTMENT_STORE_1F, 2, 2
	waitstate
	releaseall
	end

LilycoveLift_To2F::
	warp MAP_HOENN_LILYCOVE_CITY_DEPARTMENT_STORE_2F, 2, 2
	waitstate
	releaseall
	end

LilycoveLift_To3F::
	warp MAP_HOENN_LILYCOVE_CITY_DEPARTMENT_STORE_3F, 2, 2
	waitstate
	releaseall
	end

LilycoveLift_To4F::
	warp MAP_HOENN_LILYCOVE_CITY_DEPARTMENT_STORE_4F, 2, 2
	waitstate
	releaseall
	end

LilycoveLift_To5F::
	warp MAP_HOENN_LILYCOVE_CITY_DEPARTMENT_STORE_5F, 2, 2
	waitstate
	releaseall
	end

Hoenn_LilycoveCity_DepartmentStore_1F_Directory::
	msgbox Hoenn_LilycoveCity_DepartmentStore_1F_Directory_Text_Tip, MSGBOX_NPC
	end

Hoenn_LilycoveCity_DepartmentStore_1F_Directory_Text_Tip::
	.string "2F: Supplies   3F: Training\n4F: TMs   5F: MAIL$"

Hoenn_LilycoveCity_DepartmentStore_1F_Rooftop::
	msgbox Hoenn_LilycoveCity_DepartmentStore_1F_Rooftop_Text_Tip, MSGBOX_NPC
	end

Hoenn_LilycoveCity_DepartmentStore_1F_Rooftop_Text_Tip::
	.string "The lift stops at 5F. Take the\nstairs up to the drink machines.$"
