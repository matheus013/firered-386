Hoenn_LavaridgeTown_Gym_1F_MapScripts::
	.byte 0

HoennGym_Flannery::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_FLANNERY, HoennGym_Flannery_After
	trainerbattle_double TRAINER_LEADER_FLANNERY, HoennGym_Flannery_Intro, HoennGym_Flannery_Loss, HoennGym_Text_Pair, HoennGym_Flannery_Won
	end

HoennGym_Flannery_Won:
	msgbox HoennGym_Text_Flannery, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_Flannery_After:
	msgbox HoennGym_Flannery_Text_After, MSGBOX_NPC
	end

HoennGym_Text_Flannery::
	.string "HEAT BADGE recorded!$"

HoennGym_Flannery_Intro::
	.string "The steam gives me away.\nI'm fired up already!$"
HoennGym_Flannery_Loss::
	.string "I need to cool off!$"
HoennGym_Flannery_Text_After::
	.string "After a tough match I soak\nin the LAVARIDGE hot springs.$"
