Johto_OlivineCity_Gym_MapScripts::
	.byte 0

JohtoGym_Jasmine::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_JASMINE, JohtoGym_Jasmine_Won
	trainerbattle_double TRAINER_JOHTO_JASMINE, JohtoGym_Jasmine_Text_Start, JohtoGym_Jasmine_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Jasmine_Won
	end

JohtoGym_Jasmine_Won::
	msgbox JohtoGym_Jasmine_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Jasmine_Text_Start::
	.string "JASMINE: Show me how your\npartners fight together!$"
JohtoGym_Jasmine_Text_Lost::
	.string "JASMINE: Well played!$"
JohtoGym_Jasmine_Text_Badge::
	.string "JASMINE: You earned the\nMINERAL BADGE!$"
