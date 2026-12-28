Johto_TrainerHill_3F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Hill_Check3
	.byte 0

Hill_Check3::
	setflag FLAG_TEMP_1
	goto_if_defeated TRAINER_JOHTO_HILL_3, Hill_Checked3
	clearflag FLAG_TEMP_1
Hill_Checked3:
	end

Hill_Floor3::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	trainerbattle_double TRAINER_JOHTO_HILL_3, Hill_Text_Round3, Hill_Text_Lost, Hill_Text_Pair, Hill_Won
	end

Hill_Text_Round3::
	.string "TRAINER HILL, round 3!\nShow me your teamwork!$"
