Hoenn_PetalburgCity_Gym_MapScripts::
	.byte 0

HoennGym_Norman::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_NORMAN, HoennGym_Norman_After
	trainerbattle_double TRAINER_LEADER_NORMAN, HoennGym_Text_Intro, HoennGym_Text_Loss, HoennGym_Text_Pair, HoennGym_Norman_Won
	end

HoennGym_Norman_Won:
	msgbox HoennGym_Text_Norman, MSGBOX_DEFAULT
	releaseall
	end

HoennGym_Norman_After:
	msgbox HoennGym_Text_Norman, MSGBOX_NPC
	end

HoennGym_Text_Norman::
	.string "BALANCE BADGE recorded!\pShow your eight wins at\nEVER GRANDE.$"
