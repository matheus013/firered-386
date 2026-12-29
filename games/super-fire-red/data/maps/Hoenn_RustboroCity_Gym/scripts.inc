Hoenn_RustboroCity_Gym_MapScripts::
	.byte 0

HoennGym_Roxanne::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_ROXANNE, HoennGym_Roxanne_After
	trainerbattle_double TRAINER_LEADER_ROXANNE, HoennGym_Roxanne_Intro, HoennGym_Roxanne_Loss, HoennGym_Text_Pair, HoennGym_Roxanne_Won
	end

HoennGym_Roxanne_Won:
	msgbox HoennGym_Text_Roxanne, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_Roxanne_After:
	msgbox HoennGym_Roxanne_Text_After, MSGBOX_NPC
	end

HoennGym_Text_Roxanne::
	.string "STONE BADGE recorded!$"

HoennGym_Text_Pair::
	.string "Bring two fit POKéMON for\nthe doubles challenge.$"

HoennGym_Roxanne_Intro::
	.string "Today's lesson is about\nrock formations. Ready?$"
HoennGym_Roxanne_Loss::
	.string "An excellent answer!$"
HoennGym_Roxanne_Text_After::
	.string "I take my class to RUSTURF\nTUNNEL to study the rocks.$"

HoennGym_CheckEight::
	goto_if_not_defeated TRAINER_LEADER_ROXANNE, EventScript_Return
	goto_if_not_defeated TRAINER_LEADER_BRAWLY, EventScript_Return
	goto_if_not_defeated TRAINER_LEADER_WATTSON, EventScript_Return
	goto_if_not_defeated TRAINER_LEADER_FLANNERY, EventScript_Return
	goto_if_not_defeated TRAINER_LEADER_NORMAN, EventScript_Return
	goto_if_not_defeated TRAINER_LEADER_WINONA, EventScript_Return
	goto_if_not_defeated TRAINER_LEADER_TATE_LIZA, EventScript_Return
	goto_if_not_defeated TRAINER_LEADER_JUAN, EventScript_Return
	msgbox HoennGym_Eight, MSGBOX_DEFAULT
	return

HoennGym_Eight::
	.string "All eight wins! Take your team\nto the LEAGUE at EVER GRANDE.$"
