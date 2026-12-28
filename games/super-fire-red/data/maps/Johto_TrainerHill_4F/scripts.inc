Johto_TrainerHill_4F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Hill_Check4
	.byte 0

Hill_Check4::
	setflag FLAG_TEMP_1
	goto_if_defeated TRAINER_JOHTO_HILL_4, Hill_Checked4
	clearflag FLAG_TEMP_1
Hill_Checked4:
	end

Hill_Floor4::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	trainerbattle_double TRAINER_JOHTO_HILL_4, Hill_Text_Round4, Hill_Text_Lost, Hill_Text_Pair, Hill_Won
	end

Hill_Text_Round4::
	.string "TRAINER HILL, round 4!\nShow me your teamwork!$"
