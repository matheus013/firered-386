Hoenn_SootopolisCity_Gym_1F_MapScripts::
	.byte 0

HoennGym_Juan::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_JUAN, HoennGym_Juan_After
	trainerbattle_double TRAINER_LEADER_JUAN, HoennGym_Text_Intro, HoennGym_Text_Loss, HoennGym_Text_Pair, HoennGym_Juan_Won
	end

HoennGym_Juan_Won:
	msgbox HoennGym_Text_Juan, MSGBOX_DEFAULT
	releaseall
	end

HoennGym_Juan_After:
	msgbox HoennGym_Text_Juan, MSGBOX_NPC
	end

HoennGym_Text_Juan::
	.string "RAIN BADGE recorded!\pShow your eight wins at\nEVER GRANDE.$"
