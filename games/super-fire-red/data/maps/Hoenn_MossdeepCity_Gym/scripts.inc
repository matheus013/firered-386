Hoenn_MossdeepCity_Gym_MapScripts::
	.byte 0

HoennGym_TateLiza::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_TATE_LIZA, HoennGym_TateLiza_After
	trainerbattle_double TRAINER_LEADER_TATE_LIZA, HoennGym_TateLiza_Intro, HoennGym_TateLiza_Loss, HoennGym_Text_Pair, HoennGym_TateLiza_Won
	end

HoennGym_TateLiza_Won:
	msgbox HoennGym_Text_TateLiza, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_TateLiza_After:
	msgbox HoennGym_TateLiza_Text_After, MSGBOX_NPC
	end

HoennGym_Text_TateLiza::
	.string "MIND BADGE recorded!$"

HoennGym_TateLiza_Intro::
	.string "TATE: We think alike.\nLIZA: But we move apart!$"
HoennGym_TateLiza_Loss::
	.string "BOTH: You read us!$"
HoennGym_TateLiza_Text_After::
	.string "LIZA: We count stars from the\nroof of the SPACE CENTER.$"
