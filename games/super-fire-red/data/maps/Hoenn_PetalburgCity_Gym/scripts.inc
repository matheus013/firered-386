Hoenn_PetalburgCity_Gym_MapScripts::
	.byte 0

HoennGym_Norman::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_NORMAN, HoennGym_Norman_After
	trainerbattle_double TRAINER_LEADER_NORMAN, HoennGym_Norman_Intro, HoennGym_Norman_Loss, HoennGym_Text_Pair, HoennGym_Norman_Won
	end

HoennGym_Norman_Won:
	msgbox HoennGym_Text_Norman, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_Norman_After:
	msgbox HoennGym_Norman_Text_After, MSGBOX_NPC
	end

HoennGym_Text_Norman::
	.string "BALANCE BADGE recorded!$"

HoennGym_Norman_Intro::
	.string "I train my pair to cover\neach other's weak spots.$"
HoennGym_Norman_Loss::
	.string "Solid teamwork.$"
HoennGym_Norman_Text_After::
	.string "Sometimes the best move is\nto protect your partner.$"
