Johto_GoldenrodCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, GoldenrodMaze_Load
	.byte 0

GoldenrodMaze_Load::
	setmetatile 7, 7, 0x2e8, 0
	setmetatile 26, 10, 0x2e8, 0
	setmetatile 15, 10, 0x2fb, 1
	setmetatile 15, 9, 0x2fb, 1
	call_if_eq VAR_TEMP_2, 1, GoldenrodMaze_ClearWest
	call_if_eq VAR_TEMP_3, 1, GoldenrodMaze_ClearEast
	end

GoldenrodMaze_ClearWest::
	setmetatile 7, 7, 0x304, 0
	setmetatile 15, 10, 0x304, 0
	return

GoldenrodMaze_ClearEast::
	setmetatile 26, 10, 0x304, 0
	setmetatile 15, 9, 0x304, 0
	return

Johto_GoldenrodCity_Gym_West::
	lockall
	setvar VAR_TEMP_2, 1
	call GoldenrodMaze_ClearWest
	goto GoldenrodMaze_Chime

Johto_GoldenrodCity_Gym_East::
	lockall
	setvar VAR_TEMP_3, 1
	call GoldenrodMaze_ClearEast

GoldenrodMaze_Chime::
	special DrawWholeMapView
	playse SE_PIN
	waitse
	goto_if_eq VAR_TEMP_2, 0, GoldenrodMaze_End
	goto_if_eq VAR_TEMP_3, 0, GoldenrodMaze_End
	playse SE_SUCCESS
	waitse
GoldenrodMaze_End::
	releaseall
	end

Johto_GoldenrodCity_Gym_Guide::
	lock
	faceplayer
	goto_if_eq VAR_TEMP_2, 0, GoldenrodMaze_Hint
	goto_if_eq VAR_TEMP_3, 0, GoldenrodMaze_Hint
	msgbox Johto_GoldenrodCity_Gym_Text_Open, MSGBOX_DEFAULT
	release
	end

GoldenrodMaze_Hint::
	msgbox Johto_GoldenrodCity_Gym_Text_Hint, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_Gym_Text_Hint::
	.string "Step on both mats, one on\neach side, to clear the path.$"

Johto_GoldenrodCity_Gym_Text_Open::
	.string "The path to the podium\nis clear!$"

JohtoGym_Whitney::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_WHITNEY, JohtoGym_Whitney_After
	trainerbattle_double TRAINER_JOHTO_WHITNEY, JohtoGym_Whitney_Text_Start, JohtoGym_Whitney_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Whitney_Won
	end

JohtoGym_Whitney_Won::
	msgbox JohtoGym_Whitney_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Whitney_After::
	msgbox JohtoGym_Whitney_Text_After, MSGBOX_DEFAULT
	release
	end

JohtoGym_Whitney_Text_Start::
	.string "Two cute faces! Which one\nwill you watch first?$"
JohtoGym_Whitney_Text_Lost::
	.string "Hey! I was winning!$"
JohtoGym_Whitney_Text_After::
	.string "I might call the RADIO TOWER\nand ask for a victory song.$"
JohtoGym_Whitney_Text_Badge::
	.string "WHITNEY: You earned the\nPLAIN BADGE!$"
