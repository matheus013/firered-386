Hoenn_FortreeCity_Gym_MapScripts::
	.byte 0

HoennGym_Winona::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_WINONA, HoennGym_Winona_After
	trainerbattle_double TRAINER_LEADER_WINONA, HoennGym_Winona_Intro, HoennGym_Winona_Loss, HoennGym_Text_Pair, HoennGym_Winona_Won
	end

HoennGym_Winona_Won:
	msgbox HoennGym_Text_Winona, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_Winona_After:
	msgbox HoennGym_Winona_Text_After, MSGBOX_NPC
	end

HoennGym_Text_Winona::
	.string "FEATHER BADGE recorded!$"

HoennGym_Winona_Intro::
	.string "From above FORTREE I can\nread the wind. Can you?$"
HoennGym_Winona_Loss::
	.string "A perfect turn!$"
HoennGym_Winona_Text_After::
	.string "The WEATHER INSTITUTE knows\nwhen the winds will shift.$"
