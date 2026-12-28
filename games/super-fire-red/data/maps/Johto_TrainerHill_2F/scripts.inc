Johto_TrainerHill_2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Hill_Check2
	.byte 0

Hill_Check2::
	setflag FLAG_TEMP_1
	goto_if_defeated TRAINER_JOHTO_HILL_2, Hill_Checked2
	clearflag FLAG_TEMP_1
Hill_Checked2:
	end

Hill_Floor2::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	trainerbattle_double TRAINER_JOHTO_HILL_2, Hill_Text_Round2, Hill_Text_Lost, Hill_Text_Pair, Hill_Won
	end

Hill_Text_Round2::
	.string "TRAINER HILL, round 2!\nShow me your teamwork!$"
