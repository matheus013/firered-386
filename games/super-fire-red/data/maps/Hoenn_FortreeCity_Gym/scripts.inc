Hoenn_FortreeCity_Gym_MapScripts::
	.byte 0

HoennGym_Winona::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_WINONA, HoennGym_Winona_After
	trainerbattle_double TRAINER_LEADER_WINONA, HoennGym_Text_Intro, HoennGym_Text_Loss, HoennGym_Text_Pair, HoennGym_Winona_Won
	end

HoennGym_Winona_Won:
	msgbox HoennGym_Text_Winona, MSGBOX_DEFAULT
	releaseall
	end

HoennGym_Winona_After:
	msgbox HoennGym_Text_Winona, MSGBOX_NPC
	end

HoennGym_Text_Winona::
	.string "FEATHER BADGE recorded!\pShow your eight wins at\nEVER GRANDE.$"
