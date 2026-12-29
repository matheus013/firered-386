Johto_OlivineCity_Gym_MapScripts::
	.byte 0

JohtoGym_Jasmine::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_JASMINE, JohtoGym_Jasmine_After
	trainerbattle_double TRAINER_JOHTO_JASMINE, JohtoGym_Jasmine_Text_Start, JohtoGym_Jasmine_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Jasmine_Won
	end

JohtoGym_Jasmine_Won::
	msgbox JohtoGym_Jasmine_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Jasmine_After::
	goto_if_ge VAR_0x40F8, 3, Jasmine_Healthy
	msgbox JohtoGym_Jasmine_Text_After, MSGBOX_DEFAULT
	release
	end

JohtoGym_Jasmine_Text_Start::
	.string "Steel can bend to shield\na friend. Shall we begin?$"
JohtoGym_Jasmine_Text_Lost::
	.string "You found a gap!$"
JohtoGym_Jasmine_Text_After::
	.string "AMPHAROS needs help at the\nLIGHTHOUSE. Please visit it.$"
JohtoGym_Jasmine_Text_Badge::
	.string "JASMINE: You earned the\nMINERAL BADGE!$"

Jasmine_Healthy::
	msgbox Jasmine_Home, MSGBOX_DEFAULT
	release
	end

Jasmine_Home::
	.string "AMPHAROS is shining again!\nI can see the boats come home.$"
