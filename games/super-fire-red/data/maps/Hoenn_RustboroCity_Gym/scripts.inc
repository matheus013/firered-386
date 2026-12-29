Hoenn_RustboroCity_Gym_MapScripts::
	.byte 0

HoennGym_Roxanne::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_ROXANNE, HoennGym_Roxanne_After
	trainerbattle_double TRAINER_LEADER_ROXANNE, HoennGym_Text_Intro, HoennGym_Text_Loss, HoennGym_Text_Pair, HoennGym_Roxanne_Won
	end

HoennGym_Roxanne_Won:
	msgbox HoennGym_Text_Roxanne, MSGBOX_DEFAULT
	releaseall
	end

HoennGym_Roxanne_After:
	msgbox HoennGym_Text_Roxanne, MSGBOX_NPC
	end

HoennGym_Text_Roxanne::
	.string "STONE BADGE recorded!\pShow your eight wins at\nEVER GRANDE.$"

HoennGym_Text_Intro::
	.string "HOENN challenges are doubles.\nLet's begin!$"

HoennGym_Text_Loss::
	.string "Your pair prevailed!$"

HoennGym_Text_Pair::
	.string "Bring two fit POKéMON for\nthe doubles challenge.$"
