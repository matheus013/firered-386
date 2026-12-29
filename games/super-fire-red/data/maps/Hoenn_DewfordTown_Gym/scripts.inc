Hoenn_DewfordTown_Gym_MapScripts::
	.byte 0

HoennGym_Brawly::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_BRAWLY, HoennGym_Brawly_After
	trainerbattle_double TRAINER_LEADER_BRAWLY, HoennGym_Brawly_Intro, HoennGym_Brawly_Loss, HoennGym_Text_Pair, HoennGym_Brawly_Won
	end

HoennGym_Brawly_Won:
	msgbox HoennGym_Text_Brawly, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_Brawly_After:
	msgbox HoennGym_Brawly_Text_After, MSGBOX_NPC
	end

HoennGym_Text_Brawly::
	.string "KNUCKLE BADGE recorded!$"

HoennGym_Brawly_Intro::
	.string "One wave lifts the next.\nFeel that swell?$"
HoennGym_Brawly_Loss::
	.string "You rode it out!$"
HoennGym_Brawly_Text_After::
	.string "At GRANITE CAVE I practice\nfighting by sound alone.$"
