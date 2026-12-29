Johto_MahoganyTown_Gym_MapScripts::
	.byte 0

JohtoGym_Pryce::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_PRYCE, JohtoGym_Pryce_Won
	trainerbattle_double TRAINER_JOHTO_PRYCE, JohtoGym_Pryce_Text_Start, JohtoGym_Pryce_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Pryce_Won
	end

JohtoGym_Pryce_Won::
	msgbox JohtoGym_Pryce_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Pryce_Text_Start::
	.string "PRYCE: Show me how your\npartners fight together!$"
JohtoGym_Pryce_Text_Lost::
	.string "PRYCE: Well played!$"
JohtoGym_Pryce_Text_Badge::
	.string "PRYCE: You earned the\nGLACIER BADGE!$"
