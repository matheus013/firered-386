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
	goto_if_defeated TRAINER_JOHTO_MORTY, JohtoGym_Morty_Won
	trainerbattle_double TRAINER_JOHTO_MORTY, JohtoGym_Morty_Text_Start, JohtoGym_Morty_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Morty_Won
	end

JohtoGym_Morty_Won::
	msgbox JohtoGym_Morty_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Morty_Text_Start::
	.string "MORTY: Show me how your\npartners fight together!$"
JohtoGym_Morty_Text_Lost::
	.string "MORTY: Well played!$"
JohtoGym_Morty_Text_Badge::
	.string "MORTY: You earned the\nFOG BADGE!$"
