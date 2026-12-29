Hoenn_SootopolisCity_Gym_1F_MapScripts::
	.byte 0

HoennGym_Juan::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_JUAN, HoennGym_Juan_After
	trainerbattle_double TRAINER_LEADER_JUAN, HoennGym_Juan_Intro, HoennGym_Juan_Loss, HoennGym_Text_Pair, HoennGym_Juan_Won
	end

HoennGym_Juan_Won:
	msgbox HoennGym_Text_Juan, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_Juan_After:
	msgbox HoennGym_Juan_Text_After, MSGBOX_NPC
	end

HoennGym_Text_Juan::
	.string "RAIN BADGE recorded!$"

HoennGym_Juan_Intro::
	.string "Water takes any shape.\nShow me your finest style!$"
HoennGym_Juan_Loss::
	.string "Such elegance!$"
HoennGym_Juan_Text_After::
	.string "Ask at EVER GRANDE about\nyour eight GYM victories.$"
