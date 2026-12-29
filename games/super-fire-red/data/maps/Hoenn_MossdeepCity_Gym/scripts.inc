Hoenn_MossdeepCity_Gym_MapScripts::
	.byte 0

HoennGym_TateLiza::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_TATE_LIZA, HoennGym_TateLiza_After
	trainerbattle_double TRAINER_LEADER_TATE_LIZA, HoennGym_Text_Intro, HoennGym_Text_Loss, HoennGym_Text_Pair, HoennGym_TateLiza_Won
	end

HoennGym_TateLiza_Won:
	msgbox HoennGym_Text_TateLiza, MSGBOX_DEFAULT
	releaseall
	end

HoennGym_TateLiza_After:
	msgbox HoennGym_Text_TateLiza, MSGBOX_NPC
	end

HoennGym_Text_TateLiza::
	.string "MIND BADGE recorded!\pShow your eight wins at\nEVER GRANDE.$"
