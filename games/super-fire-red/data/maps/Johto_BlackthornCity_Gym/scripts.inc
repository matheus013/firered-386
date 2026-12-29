Johto_BlackthornCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, BlackthornLift_Load
	.byte 0

BlackthornLift_Load::
	call_if_ge VAR_TEMP_1, 1, BlackthornLift_Restore1
	call_if_ge VAR_TEMP_1, 2, BlackthornLift_Restore2
	call_if_ge VAR_TEMP_1, 3, BlackthornLift_Restore3
	call_if_ge VAR_TEMP_1, 4, BlackthornLift_Restore4
	end

BlackthornLift_Deploy1::
	lockall
	playse SE_BANG
	call BlackthornLift_1_0
	special DrawWholeMapView
	delay 5
	call BlackthornLift_1_1
	special DrawWholeMapView
	delay 5
	call BlackthornLift_1_2
	special DrawWholeMapView
	delay 5
	call BlackthornLift_1_3
	special DrawWholeMapView
	delay 5
	call BlackthornLift_1_4
	special DrawWholeMapView
	delay 5
	call BlackthornLift_1_5
	special DrawWholeMapView
	delay 5
	call BlackthornLift_1_6
	special DrawWholeMapView
	delay 5
	call BlackthornLift_1_7
	special DrawWholeMapView
	delay 5
	setvar VAR_TEMP_1, 1
	releaseall
	end

BlackthornLift_Restore1::
	call BlackthornLift_1_0
	call BlackthornLift_1_1
	call BlackthornLift_1_2
	call BlackthornLift_1_3
	call BlackthornLift_1_4
	call BlackthornLift_1_5
	call BlackthornLift_1_6
	call BlackthornLift_1_7
	return

BlackthornLift_1_0::
	setmetatile 19, 54, 0x35a, 0
	setmetatile 20, 54, 0x35a, 0
	setmetatile 21, 54, 0x35a, 0
	return

BlackthornLift_1_1::
	setmetatile 19, 53, 0x35a, 0
	setmetatile 20, 53, 0x35a, 0
	setmetatile 21, 53, 0x35a, 0
	return

BlackthornLift_1_2::
	setmetatile 19, 52, 0x35a, 0
	setmetatile 20, 52, 0x35a, 0
	setmetatile 21, 52, 0x35a, 0
	return

BlackthornLift_1_3::
	setmetatile 19, 51, 0x35a, 0
	setmetatile 20, 51, 0x35a, 0
	setmetatile 21, 51, 0x35a, 0
	return

BlackthornLift_1_4::
	setmetatile 19, 50, 0x35a, 0
	setmetatile 20, 50, 0x35a, 0
	setmetatile 21, 50, 0x35a, 0
	return

BlackthornLift_1_5::
	setmetatile 19, 49, 0x35a, 0
	setmetatile 20, 49, 0x35a, 0
	setmetatile 21, 49, 0x35a, 0
	return

BlackthornLift_1_6::
	setmetatile 19, 48, 0x35a, 0
	setmetatile 20, 48, 0x35a, 0
	setmetatile 21, 48, 0x35a, 0
	return

BlackthornLift_1_7::
	setmetatile 19, 47, 0x35a, 0
	setmetatile 20, 47, 0x35a, 0
	setmetatile 21, 47, 0x35a, 0
	return

BlackthornLift_Deploy2::
	lockall
	playse SE_BANG
	call BlackthornLift_2_0
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_1
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_2
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_3
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_4
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_5
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_6
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_7
	special DrawWholeMapView
	delay 5
	call BlackthornLift_2_8
	special DrawWholeMapView
	delay 5
	setvar VAR_TEMP_1, 2
	releaseall
	end

BlackthornLift_Restore2::
	call BlackthornLift_2_0
	call BlackthornLift_2_1
	call BlackthornLift_2_2
	call BlackthornLift_2_3
	call BlackthornLift_2_4
	call BlackthornLift_2_5
	call BlackthornLift_2_6
	call BlackthornLift_2_7
	call BlackthornLift_2_8
	return

BlackthornLift_2_0::
	setmetatile 17, 40, 0x35a, 0
	setmetatile 18, 40, 0x35a, 0
	setmetatile 19, 40, 0x35a, 0
	return

BlackthornLift_2_1::
	setmetatile 17, 39, 0x35a, 0
	setmetatile 18, 39, 0x35a, 0
	setmetatile 19, 39, 0x35a, 0
	return

BlackthornLift_2_2::
	setmetatile 17, 38, 0x35a, 0
	setmetatile 18, 38, 0x35a, 0
	setmetatile 19, 38, 0x35a, 0
	return

BlackthornLift_2_3::
	setmetatile 17, 37, 0x35a, 0
	setmetatile 18, 37, 0x35a, 0
	setmetatile 19, 37, 0x35a, 0
	return

BlackthornLift_2_4::
	setmetatile 17, 36, 0x35a, 0
	setmetatile 18, 36, 0x35a, 0
	setmetatile 19, 36, 0x35a, 0
	return

BlackthornLift_2_5::
	setmetatile 17, 35, 0x35a, 0
	setmetatile 18, 35, 0x35a, 0
	setmetatile 19, 35, 0x35a, 0
	return

BlackthornLift_2_6::
	setmetatile 20, 32, 0x359, 0
	setmetatile 20, 33, 0x35a, 0
	setmetatile 20, 34, 0x35a, 0
	setmetatile 20, 35, 0x361, 1
	return

BlackthornLift_2_7::
	setmetatile 21, 32, 0x359, 0
	setmetatile 21, 33, 0x35a, 0
	setmetatile 21, 34, 0x35a, 0
	setmetatile 21, 35, 0x361, 1
	return

BlackthornLift_2_8::
	setmetatile 22, 32, 0x359, 0
	setmetatile 22, 33, 0x35a, 0
	setmetatile 22, 34, 0x35a, 0
	setmetatile 22, 35, 0x361, 1
	return

BlackthornLift_Deploy3::
	lockall
	playse SE_BANG
	call BlackthornLift_3_0
	special DrawWholeMapView
	delay 5
	call BlackthornLift_3_1
	special DrawWholeMapView
	delay 5
	call BlackthornLift_3_2
	special DrawWholeMapView
	delay 5
	call BlackthornLift_3_3
	special DrawWholeMapView
	delay 5
	call BlackthornLift_3_4
	special DrawWholeMapView
	delay 5
	call BlackthornLift_3_5
	special DrawWholeMapView
	delay 5
	call BlackthornLift_3_6
	special DrawWholeMapView
	delay 5
	setvar VAR_TEMP_1, 3
	releaseall
	end

BlackthornLift_Restore3::
	call BlackthornLift_3_0
	call BlackthornLift_3_1
	call BlackthornLift_3_2
	call BlackthornLift_3_3
	call BlackthornLift_3_4
	call BlackthornLift_3_5
	call BlackthornLift_3_6
	return

BlackthornLift_3_0::
	setmetatile 23, 26, 0x359, 0
	setmetatile 23, 27, 0x35a, 0
	setmetatile 23, 28, 0x35a, 0
	setmetatile 23, 29, 0x361, 1
	return

BlackthornLift_3_1::
	setmetatile 22, 26, 0x359, 0
	setmetatile 22, 27, 0x35a, 0
	setmetatile 22, 28, 0x35a, 0
	setmetatile 22, 29, 0x361, 1
	return

BlackthornLift_3_2::
	setmetatile 21, 26, 0x359, 0
	setmetatile 21, 27, 0x35a, 0
	setmetatile 21, 28, 0x35a, 0
	setmetatile 21, 29, 0x361, 1
	return

BlackthornLift_3_3::
	setmetatile 20, 26, 0x359, 0
	setmetatile 20, 27, 0x35a, 0
	setmetatile 20, 28, 0x35a, 0
	setmetatile 20, 29, 0x361, 1
	return

BlackthornLift_3_4::
	setmetatile 19, 26, 0x359, 0
	setmetatile 19, 27, 0x35a, 0
	setmetatile 19, 28, 0x35a, 0
	setmetatile 19, 29, 0x361, 1
	return

BlackthornLift_3_5::
	setmetatile 18, 26, 0x359, 0
	setmetatile 18, 27, 0x35a, 0
	setmetatile 18, 28, 0x35a, 0
	setmetatile 18, 29, 0x361, 1
	return

BlackthornLift_3_6::
	setmetatile 17, 26, 0x359, 0
	setmetatile 17, 27, 0x35a, 0
	setmetatile 17, 28, 0x35a, 0
	setmetatile 17, 29, 0x361, 1
	return

BlackthornLift_Deploy4::
	lockall
	playse SE_BANG
	call BlackthornLift_4_0
	special DrawWholeMapView
	delay 5
	call BlackthornLift_4_1
	special DrawWholeMapView
	delay 5
	call BlackthornLift_4_2
	special DrawWholeMapView
	delay 5
	call BlackthornLift_4_3
	special DrawWholeMapView
	delay 5
	call BlackthornLift_4_4
	special DrawWholeMapView
	delay 5
	setvar VAR_TEMP_1, 4
	releaseall
	end

BlackthornLift_Restore4::
	call BlackthornLift_4_0
	call BlackthornLift_4_1
	call BlackthornLift_4_2
	call BlackthornLift_4_3
	call BlackthornLift_4_4
	return

BlackthornLift_4_0::
	setmetatile 19, 15, 0x35a, 0
	setmetatile 20, 15, 0x35a, 0
	setmetatile 21, 15, 0x35a, 0
	return

BlackthornLift_4_1::
	setmetatile 19, 14, 0x35a, 0
	setmetatile 20, 14, 0x35a, 0
	setmetatile 21, 14, 0x35a, 0
	return

BlackthornLift_4_2::
	setmetatile 19, 13, 0x35a, 0
	setmetatile 20, 13, 0x35a, 0
	setmetatile 21, 13, 0x35a, 0
	return

BlackthornLift_4_3::
	setmetatile 19, 12, 0x35a, 0
	setmetatile 20, 12, 0x35a, 0
	setmetatile 21, 12, 0x35a, 0
	return

BlackthornLift_4_4::
	setmetatile 19, 11, 0x35a, 0
	setmetatile 20, 11, 0x35a, 0
	setmetatile 21, 11, 0x35a, 0
	return

JohtoGym_Clair::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_CLAIR, JohtoGym_Clair_After
	trainerbattle_double TRAINER_JOHTO_CLAIR, JohtoGym_Clair_Text_Start, JohtoGym_Clair_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Clair_Won
	end

JohtoGym_Clair_Won::
	msgbox JohtoGym_Clair_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Clair_After::
	msgbox JohtoGym_Clair_Text_After, MSGBOX_DEFAULT
	release
	end

JohtoGym_Clair_Text_Start::
	.string "My dragons answer to me.\nWill your pair stand firm?$"
JohtoGym_Clair_Text_Lost::
	.string "I concede.$"
JohtoGym_Clair_Text_After::
	.string "ELM's lab tracks your wins.\nThen ask at the ROUTE 26 gate.$"
JohtoGym_Clair_Text_Badge::
	.string "CLAIR: You earned the\nRISING BADGE!$"
