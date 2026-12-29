Johto_EcruteakCity_Gym_MapScripts::
	.byte 0

Johto_EcruteakCity_Gym_LostFooting::
	warp MAP_JOHTO_ECRUTEAK_CITY_GYM, 10, 43
	waitstate
	end

JohtoGym_Morty::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_MORTY, JohtoGym_Morty_After
	trainerbattle_double TRAINER_JOHTO_MORTY, JohtoGym_Morty_Text_Start, JohtoGym_Morty_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Morty_Won
	end

JohtoGym_Morty_Won::
	msgbox JohtoGym_Morty_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Morty_After::
	msgbox JohtoGym_Morty_Text_After, MSGBOX_DEFAULT
	release
	end

JohtoGym_Morty_Text_Start::
	.string "Two shadows in the fog.\nWhich one moves first?$"
JohtoGym_Morty_Text_Lost::
	.string "The mist has lifted.$"
JohtoGym_Morty_Text_After::
	.string "At BURNED TOWER, listen for\nfootsteps below the floor.$"
JohtoGym_Morty_Text_Badge::
	.string "MORTY: You earned the\nFOG BADGE!$"
