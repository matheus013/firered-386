Hoenn_LavaridgeTown_Gym_1F_MapScripts::
	.byte 0

HoennGym_Flannery::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_FLANNERY, HoennGym_Flannery_After
	trainerbattle_double TRAINER_LEADER_FLANNERY, HoennGym_Text_Intro, HoennGym_Text_Loss, HoennGym_Text_Pair, HoennGym_Flannery_Won
	end

HoennGym_Flannery_Won:
	msgbox HoennGym_Text_Flannery, MSGBOX_DEFAULT
	releaseall
	end

HoennGym_Flannery_After:
	msgbox HoennGym_Text_Flannery, MSGBOX_NPC
	end

HoennGym_Text_Flannery::
	.string "HEAT BADGE recorded!\pShow your eight wins at\nEVER GRANDE.$"
