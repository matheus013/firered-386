Johto_TrainerHill_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Hill_Check1
	.byte 0

Hill_Check1::
	setflag FLAG_TEMP_1
	goto_if_defeated TRAINER_JOHTO_HILL_1, Hill_Checked1
	clearflag FLAG_TEMP_1
Hill_Checked1:
	end

Hill_Floor1::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	trainerbattle_double TRAINER_JOHTO_HILL_1, Hill_Text_Round1, Hill_Text_Lost, Hill_Text_Pair, Hill_Won
	end

Hill_Text_Round1::
	.string "TRAINER HILL, round 1!\nShow me your teamwork!$"
