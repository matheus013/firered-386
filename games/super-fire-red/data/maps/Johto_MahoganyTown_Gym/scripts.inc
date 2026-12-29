Johto_MahoganyTown_Gym_MapScripts::
	.byte 0

JohtoGym_Pryce::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_PRYCE, JohtoGym_Pryce_After
	trainerbattle_double TRAINER_JOHTO_PRYCE, JohtoGym_Pryce_Text_Start, JohtoGym_Pryce_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Pryce_Won
	end

JohtoGym_Pryce_Won::
	msgbox JohtoGym_Pryce_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Pryce_After::
	msgbox JohtoGym_Pryce_Text_After, MSGBOX_DEFAULT
	release
	end

JohtoGym_Pryce_Text_Start::
	.string "Ice keeps a record of every\nstep. Choose yours wisely.$"
JohtoGym_Pryce_Text_Lost::
	.string "A steady stride.$"
JohtoGym_Pryce_Text_After::
	.string "The ice in ICE PATH rewards\na long look before you slide.$"
JohtoGym_Pryce_Text_Badge::
	.string "PRYCE: You earned the\nGLACIER BADGE!$"
