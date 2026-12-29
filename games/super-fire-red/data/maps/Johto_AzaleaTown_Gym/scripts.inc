Johto_AzaleaTown_Gym_MapScripts::
	.byte 0

AzaleaLift_up:
	slide_up
	step_end

AzaleaLift_down:
	slide_down
	step_end

AzaleaLift_left:
	slide_left
	step_end

AzaleaLift_right:
	slide_right
	step_end

    .macro azalea_glide x, y, direction, rail, collision
    setmetatile \x, \y, 0x2fb, 0
    special DrawWholeMapView
    applymovement OBJ_EVENT_ID_PLAYER, AzaleaLift_\direction
    waitmovement 0
    setmetatile \x, \y, \rail, \collision
    .endm

AzaleaLift_6_39::
	lockall
	playse SE_LEDGE
	azalea_glide 6, 38, up, 0x305, 1
	azalea_glide 6, 37, up, 0x305, 0
	azalea_glide 6, 36, up, 0x305, 0
	azalea_glide 6, 35, up, 0x305, 0
	azalea_glide 6, 34, up, 0x305, 0
	azalea_glide 6, 33, up, 0x2fd, 0
	azalea_glide 7, 33, right, 0x2fe, 0
	azalea_glide 8, 33, right, 0x2fe, 0
	azalea_glide 9, 33, right, 0x2fe, 0
	azalea_glide 10, 33, right, 0x2fe, 0
	azalea_glide 11, 33, right, 0x2fd, 0
	azalea_glide 11, 32, up, 0x305, 0
	azalea_glide 11, 31, up, 0x305, 0
	azalea_glide 11, 30, up, 0x305, 0
	azalea_glide 11, 29, up, 0x305, 0
	azalea_glide 11, 28, up, 0x2f5, 1
	azalea_glide 11, 27, up, 0x2f4, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_11_27::
	lockall
	playse SE_LEDGE
	azalea_glide 11, 28, down, 0x2f5, 1
	azalea_glide 11, 29, down, 0x305, 0
	azalea_glide 11, 30, down, 0x305, 0
	azalea_glide 11, 31, down, 0x305, 0
	azalea_glide 11, 32, down, 0x305, 0
	azalea_glide 11, 33, down, 0x2fd, 0
	azalea_glide 10, 33, left, 0x2fe, 0
	azalea_glide 9, 33, left, 0x2fe, 0
	azalea_glide 8, 33, left, 0x2fe, 0
	azalea_glide 7, 33, left, 0x2fe, 0
	azalea_glide 6, 33, left, 0x2fd, 0
	azalea_glide 6, 34, down, 0x305, 0
	azalea_glide 6, 35, down, 0x305, 0
	azalea_glide 6, 36, down, 0x305, 0
	azalea_glide 6, 37, down, 0x305, 0
	azalea_glide 6, 38, down, 0x305, 1
	azalea_glide 6, 39, down, 0x2fb, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_11_39::
	lockall
	playse SE_LEDGE
	azalea_glide 11, 38, up, 0x305, 1
	azalea_glide 11, 37, up, 0x305, 0
	azalea_glide 11, 36, up, 0x305, 0
	azalea_glide 11, 35, up, 0x305, 0
	azalea_glide 11, 34, up, 0x305, 0
	azalea_glide 11, 33, up, 0x2fd, 0
	azalea_glide 12, 33, right, 0x2fe, 0
	azalea_glide 13, 33, right, 0x2fe, 0
	azalea_glide 14, 33, right, 0x2fe, 0
	azalea_glide 15, 33, right, 0x2fe, 0
	azalea_glide 16, 33, right, 0x2fd, 0
	azalea_glide 16, 32, up, 0x305, 0
	azalea_glide 16, 31, up, 0x305, 0
	azalea_glide 16, 30, up, 0x305, 0
	azalea_glide 16, 29, up, 0x305, 0
	azalea_glide 16, 28, up, 0x2f5, 1
	azalea_glide 16, 27, up, 0x2f4, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_16_27::
	lockall
	playse SE_LEDGE
	azalea_glide 16, 28, down, 0x2f5, 1
	azalea_glide 16, 29, down, 0x305, 0
	azalea_glide 16, 30, down, 0x305, 0
	azalea_glide 16, 31, down, 0x305, 0
	azalea_glide 16, 32, down, 0x305, 0
	azalea_glide 16, 33, down, 0x2fd, 0
	azalea_glide 15, 33, left, 0x2fe, 0
	azalea_glide 14, 33, left, 0x2fe, 0
	azalea_glide 13, 33, left, 0x2fe, 0
	azalea_glide 12, 33, left, 0x2fe, 0
	azalea_glide 11, 33, left, 0x2fd, 0
	azalea_glide 11, 34, down, 0x305, 0
	azalea_glide 11, 35, down, 0x305, 0
	azalea_glide 11, 36, down, 0x305, 0
	azalea_glide 11, 37, down, 0x305, 0
	azalea_glide 11, 38, down, 0x305, 1
	azalea_glide 11, 39, down, 0x2fb, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_16_39::
	lockall
	playse SE_LEDGE
	azalea_glide 16, 38, up, 0x305, 1
	azalea_glide 16, 37, up, 0x305, 0
	azalea_glide 16, 36, up, 0x305, 0
	azalea_glide 16, 35, up, 0x305, 0
	azalea_glide 16, 34, up, 0x305, 0
	azalea_glide 16, 33, up, 0x2fd, 0
	azalea_glide 15, 33, left, 0x2fe, 0
	azalea_glide 14, 33, left, 0x2fe, 0
	azalea_glide 13, 33, left, 0x2fe, 0
	azalea_glide 12, 33, left, 0x2fe, 0
	azalea_glide 11, 33, left, 0x2fd, 0
	azalea_glide 10, 33, left, 0x2fe, 0
	azalea_glide 9, 33, left, 0x2fe, 0
	azalea_glide 8, 33, left, 0x2fe, 0
	azalea_glide 7, 33, left, 0x2fe, 0
	azalea_glide 6, 33, left, 0x2fd, 0
	azalea_glide 6, 32, up, 0x305, 0
	azalea_glide 6, 31, up, 0x305, 0
	azalea_glide 6, 30, up, 0x305, 0
	azalea_glide 6, 29, up, 0x305, 0
	azalea_glide 6, 28, up, 0x2f5, 1
	azalea_glide 6, 27, up, 0x2f4, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_6_27::
	lockall
	playse SE_LEDGE
	azalea_glide 6, 28, down, 0x2f5, 1
	azalea_glide 6, 29, down, 0x305, 0
	azalea_glide 6, 30, down, 0x305, 0
	azalea_glide 6, 31, down, 0x305, 0
	azalea_glide 6, 32, down, 0x305, 0
	azalea_glide 6, 33, down, 0x2fd, 0
	azalea_glide 7, 33, right, 0x2fe, 0
	azalea_glide 8, 33, right, 0x2fe, 0
	azalea_glide 9, 33, right, 0x2fe, 0
	azalea_glide 10, 33, right, 0x2fe, 0
	azalea_glide 11, 33, right, 0x2fd, 0
	azalea_glide 12, 33, right, 0x2fe, 0
	azalea_glide 13, 33, right, 0x2fe, 0
	azalea_glide 14, 33, right, 0x2fe, 0
	azalea_glide 15, 33, right, 0x2fe, 0
	azalea_glide 16, 33, right, 0x2fd, 0
	azalea_glide 16, 34, down, 0x305, 0
	azalea_glide 16, 35, down, 0x305, 0
	azalea_glide 16, 36, down, 0x305, 0
	azalea_glide 16, 37, down, 0x305, 0
	azalea_glide 16, 38, down, 0x305, 1
	azalea_glide 16, 39, down, 0x2fb, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_6_23::
	lockall
	playse SE_LEDGE
	azalea_glide 6, 22, up, 0x305, 1
	azalea_glide 6, 21, up, 0x305, 0
	azalea_glide 6, 20, up, 0x305, 0
	azalea_glide 6, 19, up, 0x305, 0
	azalea_glide 6, 18, up, 0x305, 0
	azalea_glide 6, 17, up, 0x2fd, 0
	azalea_glide 6, 16, up, 0x305, 0
	azalea_glide 6, 15, up, 0x305, 0
	azalea_glide 6, 14, up, 0x305, 0
	azalea_glide 6, 13, up, 0x305, 0
	azalea_glide 6, 12, up, 0x2f5, 1
	azalea_glide 6, 11, up, 0x2f4, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_6_11::
	lockall
	playse SE_LEDGE
	azalea_glide 6, 12, down, 0x2f5, 1
	azalea_glide 6, 13, down, 0x305, 0
	azalea_glide 6, 14, down, 0x305, 0
	azalea_glide 6, 15, down, 0x305, 0
	azalea_glide 6, 16, down, 0x305, 0
	azalea_glide 6, 17, down, 0x2fd, 0
	azalea_glide 6, 18, down, 0x305, 0
	azalea_glide 6, 19, down, 0x305, 0
	azalea_glide 6, 20, down, 0x305, 0
	azalea_glide 6, 21, down, 0x305, 0
	azalea_glide 6, 22, down, 0x305, 1
	azalea_glide 6, 23, down, 0x2fb, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_11_23::
	lockall
	playse SE_LEDGE
	azalea_glide 11, 22, up, 0x305, 1
	azalea_glide 11, 21, up, 0x305, 0
	azalea_glide 11, 20, up, 0x305, 0
	azalea_glide 11, 19, up, 0x305, 0
	azalea_glide 11, 18, up, 0x305, 0
	azalea_glide 11, 17, up, 0x2fd, 0
	azalea_glide 12, 17, right, 0x2fe, 0
	azalea_glide 13, 17, right, 0x2fe, 0
	azalea_glide 14, 17, right, 0x2fe, 0
	azalea_glide 15, 17, right, 0x2fe, 0
	azalea_glide 16, 17, right, 0x2fd, 0
	azalea_glide 16, 16, up, 0x305, 0
	azalea_glide 16, 15, up, 0x305, 0
	azalea_glide 16, 14, up, 0x305, 0
	azalea_glide 16, 13, up, 0x305, 0
	azalea_glide 16, 12, up, 0x2f5, 1
	azalea_glide 16, 11, up, 0x2f4, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_16_11::
	lockall
	playse SE_LEDGE
	azalea_glide 16, 12, down, 0x2f5, 1
	azalea_glide 16, 13, down, 0x305, 0
	azalea_glide 16, 14, down, 0x305, 0
	azalea_glide 16, 15, down, 0x305, 0
	azalea_glide 16, 16, down, 0x305, 0
	azalea_glide 16, 17, down, 0x2fd, 0
	azalea_glide 15, 17, left, 0x2fe, 0
	azalea_glide 14, 17, left, 0x2fe, 0
	azalea_glide 13, 17, left, 0x2fe, 0
	azalea_glide 12, 17, left, 0x2fe, 0
	azalea_glide 11, 17, left, 0x2fd, 0
	azalea_glide 11, 18, down, 0x305, 0
	azalea_glide 11, 19, down, 0x305, 0
	azalea_glide 11, 20, down, 0x305, 0
	azalea_glide 11, 21, down, 0x305, 0
	azalea_glide 11, 22, down, 0x305, 1
	azalea_glide 11, 23, down, 0x2fb, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_16_23::
	lockall
	playse SE_LEDGE
	azalea_glide 16, 22, up, 0x305, 1
	azalea_glide 16, 21, up, 0x305, 0
	azalea_glide 16, 20, up, 0x305, 0
	azalea_glide 16, 19, up, 0x305, 0
	azalea_glide 16, 18, up, 0x305, 0
	azalea_glide 16, 17, up, 0x2fd, 0
	azalea_glide 15, 17, left, 0x2fe, 0
	azalea_glide 14, 17, left, 0x2fe, 0
	azalea_glide 13, 17, left, 0x2fe, 0
	azalea_glide 12, 17, left, 0x2fe, 0
	azalea_glide 11, 17, left, 0x2fd, 0
	azalea_glide 11, 16, up, 0x305, 0
	azalea_glide 11, 15, up, 0x305, 0
	azalea_glide 11, 14, up, 0x305, 0
	azalea_glide 11, 13, up, 0x305, 0
	azalea_glide 11, 12, up, 0x2f5, 1
	azalea_glide 11, 11, up, 0x2f4, 0
	special DrawWholeMapView
	releaseall
	end

AzaleaLift_11_11::
	lockall
	playse SE_LEDGE
	azalea_glide 11, 12, down, 0x2f5, 1
	azalea_glide 11, 13, down, 0x305, 0
	azalea_glide 11, 14, down, 0x305, 0
	azalea_glide 11, 15, down, 0x305, 0
	azalea_glide 11, 16, down, 0x305, 0
	azalea_glide 11, 17, down, 0x2fd, 0
	azalea_glide 12, 17, right, 0x2fe, 0
	azalea_glide 13, 17, right, 0x2fe, 0
	azalea_glide 14, 17, right, 0x2fe, 0
	azalea_glide 15, 17, right, 0x2fe, 0
	azalea_glide 16, 17, right, 0x2fd, 0
	azalea_glide 16, 18, down, 0x305, 0
	azalea_glide 16, 19, down, 0x305, 0
	azalea_glide 16, 20, down, 0x305, 0
	azalea_glide 16, 21, down, 0x305, 0
	azalea_glide 16, 22, down, 0x305, 1
	azalea_glide 16, 23, down, 0x2fb, 0
	special DrawWholeMapView
	releaseall
	end

	.purgem azalea_glide

JohtoGym_Bugsy::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_defeated TRAINER_JOHTO_BUGSY, JohtoGym_Bugsy_After
	trainerbattle_double TRAINER_JOHTO_BUGSY, JohtoGym_Bugsy_Text_Start, JohtoGym_Bugsy_Text_Lost, JohtoGym_Text_Pair, JohtoGym_Bugsy_Won
	end

JohtoGym_Bugsy_Won::
	msgbox JohtoGym_Bugsy_Text_Badge, MSGBOX_DEFAULT
	release
	end

JohtoGym_Bugsy_After::
	msgbox JohtoGym_Bugsy_Text_After, MSGBOX_DEFAULT
	release
	end

JohtoGym_Bugsy_Text_Start::
	.string "A single thread can hold\na whole team together.$"
JohtoGym_Bugsy_Text_Lost::
	.string "My web fell apart!$"
JohtoGym_Bugsy_Text_After::
	.string "In ILEX FOREST I study how\nbugs warn each other.$"
JohtoGym_Bugsy_Text_Badge::
	.string "BUGSY: You earned the\nHIVE BADGE!$"
