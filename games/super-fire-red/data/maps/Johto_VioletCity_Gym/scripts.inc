Johto_VioletCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, Johto_VioletCity_Gym_SwitchLoad
	.byte 0

Johto_VioletCity_Gym_SwitchLoad::
	setmetatile 11, 12, 0x2eb, 1
	setmetatile 12, 12, 0x2eb, 1
	setmetatile 11, 11, 0x2eb, 1
	setmetatile 12, 11, 0x2eb, 1
	setmetatile 8, 8, 0x2eb, 1
	setmetatile 9, 8, 0x2eb, 1
	setmetatile 10, 8, 0x2eb, 1
	setmetatile 8, 7, 0x2eb, 1
	setmetatile 9, 7, 0x2eb, 1
	setmetatile 10, 7, 0x2eb, 1
	setmetatile 6, 13, 0x339, 0
	call_if_ge VAR_TEMP_1, 1, Johto_VioletCity_Gym_SwitchRestore1
	call_if_ge VAR_TEMP_1, 2, Johto_VioletCity_Gym_SwitchRestore2
	end

Johto_VioletCity_Gym_Switch1::
	lockall
	playse SE_SWITCH
	delay 8
	playse SE_SLIDING_DOOR
	call Johto_VioletCity_Gym_Switch1Row0
	special DrawWholeMapView
	delay 8
	call Johto_VioletCity_Gym_Switch1Row1
	special DrawWholeMapView
	delay 8
	setvar VAR_TEMP_1, 1
	releaseall
	end

Johto_VioletCity_Gym_SwitchRestore1::
	call Johto_VioletCity_Gym_Switch1Row0
	call Johto_VioletCity_Gym_Switch1Row1
	return

Johto_VioletCity_Gym_Switch1Row0::
	setmetatile 11, 12, 0x2e6, 0
	setmetatile 12, 12, 0x2e6, 0
	return

Johto_VioletCity_Gym_Switch1Row1::
	setmetatile 11, 11, 0x2e6, 0
	setmetatile 12, 11, 0x2e6, 0
	setmetatile 6, 13, 0x2e6, 0
	setmetatile 12, 9, 0x339, 0
	return

Johto_VioletCity_Gym_Switch2::
	lockall
	playse SE_SWITCH
	delay 8
	playse SE_SLIDING_DOOR
	call Johto_VioletCity_Gym_Switch2Row0
	special DrawWholeMapView
	delay 8
	call Johto_VioletCity_Gym_Switch2Row1
	special DrawWholeMapView
	delay 8
	setvar VAR_TEMP_1, 2
	releaseall
	end

Johto_VioletCity_Gym_SwitchRestore2::
	call Johto_VioletCity_Gym_Switch2Row0
	call Johto_VioletCity_Gym_Switch2Row1
	return

Johto_VioletCity_Gym_Switch2Row0::
	setmetatile 8, 8, 0x2e6, 0
	setmetatile 9, 8, 0x2e6, 0
	setmetatile 10, 8, 0x2e6, 0
	return

Johto_VioletCity_Gym_Switch2Row1::
	setmetatile 8, 7, 0x2e6, 0
	setmetatile 9, 7, 0x2e6, 0
	setmetatile 10, 7, 0x2e6, 0
	setmetatile 12, 9, 0x2e6, 0
	return
