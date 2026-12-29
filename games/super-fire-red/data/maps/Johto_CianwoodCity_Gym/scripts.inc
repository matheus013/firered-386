Johto_CianwoodCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, Johto_CianwoodCity_Gym_SwitchLoad
	.byte 0

Johto_CianwoodCity_Gym_SwitchLoad::
	setmetatile 10, 7, 0x2dd, 1
	setmetatile 17, 7, 0x2dd, 1
	setmetatile 10, 5, 0x2dd, 1
	setmetatile 10, 3, 0x2dd, 1
	setmetatile 4, 8, 0x308, 0
	setmetatile 5, 8, 0x30a, 0
	call_if_ge VAR_TEMP_1, 1, Johto_CianwoodCity_Gym_SwitchRestore1
	call_if_ge VAR_TEMP_1, 2, Johto_CianwoodCity_Gym_SwitchRestore2
	call_if_ge VAR_TEMP_1, 3, Johto_CianwoodCity_Gym_SwitchRestore3
	end

Johto_CianwoodCity_Gym_Switch1::
	lockall
	playse SE_SWITCH
	delay 8
	playse SE_SLIDING_DOOR
	call Johto_CianwoodCity_Gym_Switch1Row0
	special DrawWholeMapView
	delay 8
	setvar VAR_TEMP_1, 1
	releaseall
	end

Johto_CianwoodCity_Gym_SwitchRestore1::
	call Johto_CianwoodCity_Gym_Switch1Row0
	return

Johto_CianwoodCity_Gym_Switch1Row0::
	setmetatile 10, 7, 0x2df, 0
	setmetatile 17, 7, 0x2df, 0
	setmetatile 4, 8, 0x2ea, 0
	setmetatile 5, 8, 0x2ea, 0
	setmetatile 14, 6, 0x308, 0
	setmetatile 15, 6, 0x30a, 0
	return

Johto_CianwoodCity_Gym_Switch2::
	lockall
	playse SE_SWITCH
	delay 8
	playse SE_SLIDING_DOOR
	call Johto_CianwoodCity_Gym_Switch2Row0
	special DrawWholeMapView
	delay 8
	setvar VAR_TEMP_1, 2
	releaseall
	end

Johto_CianwoodCity_Gym_SwitchRestore2::
	call Johto_CianwoodCity_Gym_Switch2Row0
	return

Johto_CianwoodCity_Gym_Switch2Row0::
	setmetatile 10, 5, 0x2df, 0
	setmetatile 14, 6, 0x2ea, 0
	setmetatile 15, 6, 0x2ea, 0
	setmetatile 5, 4, 0x308, 0
	setmetatile 6, 4, 0x30a, 0
	return

Johto_CianwoodCity_Gym_Switch3::
	lockall
	playse SE_SWITCH
	delay 8
	playse SE_SLIDING_DOOR
	call Johto_CianwoodCity_Gym_Switch3Row0
	special DrawWholeMapView
	delay 8
	setvar VAR_TEMP_1, 3
	releaseall
	end

Johto_CianwoodCity_Gym_SwitchRestore3::
	call Johto_CianwoodCity_Gym_Switch3Row0
	return

Johto_CianwoodCity_Gym_Switch3Row0::
	setmetatile 10, 3, 0x2df, 0
	setmetatile 5, 4, 0x2ea, 0
	setmetatile 6, 4, 0x2ea, 0
	return

JohtoGym_Chuck::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_CHUCK, JohtoGym_Chuck_After
	trainerbattle_double TRAINER_JOHTO_CHUCK, JohtoGym_Chuck_Text_Start, JohtoGym_Chuck_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Chuck_Won
	end

JohtoGym_Chuck_Won::
	msgbox JohtoGym_Chuck_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Chuck_After::
	msgbox JohtoGym_Chuck_Text_After, MSGBOX_DEFAULT
	release
	end

JohtoGym_Chuck_Text_Start::
	.string "My fists make waves.\nCan you take two at once?$"
JohtoGym_Chuck_Text_Lost::
	.string "What a counter!$"
JohtoGym_Chuck_Text_After::
	.string "I train by the sea. Every wave\nmakes me reset my stance.$"
JohtoGym_Chuck_Text_Badge::
	.string "CHUCK: You earned the\nSTORM BADGE!$"
