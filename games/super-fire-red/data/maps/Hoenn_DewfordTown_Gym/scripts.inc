Hoenn_DewfordTown_Gym_MapScripts::
	.byte 0

HoennGym_Brawly::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_BRAWLY, HoennGym_Brawly_After
	trainerbattle_double TRAINER_LEADER_BRAWLY, HoennGym_Text_Intro, HoennGym_Text_Loss, HoennGym_Text_Pair, HoennGym_Brawly_Won
	end

HoennGym_Brawly_Won:
	msgbox HoennGym_Text_Brawly, MSGBOX_DEFAULT
	releaseall
	end

HoennGym_Brawly_After:
	msgbox HoennGym_Text_Brawly, MSGBOX_NPC
	end

HoennGym_Text_Brawly::
	.string "KNUCKLE BADGE recorded!\pShow your eight wins at\nEVER GRANDE.$"
