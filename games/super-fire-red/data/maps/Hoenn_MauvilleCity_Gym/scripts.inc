Hoenn_MauvilleCity_Gym_MapScripts::
	.byte 0

Hoenn_MauvilleCity_Gym_Switch1::
	goto_if_eq VAR_TEMP_1, 1, Hoenn_MauvilleCity_Gym_Done
	setvar VAR_TEMP_1, 1
	setmetatile 0, 15, 0x284, 0
	setmetatile 4, 12, 0x283, 0
	setmetatile 3, 9, 0x283, 0
	setmetatile 8, 9, 0x283, 0
	goto Hoenn_MauvilleCity_Gym_Toggle

Hoenn_MauvilleCity_Gym_Switch2::
	goto_if_eq VAR_TEMP_1, 2, Hoenn_MauvilleCity_Gym_Done
	setvar VAR_TEMP_1, 2
	setmetatile 0, 15, 0x283, 0
	setmetatile 4, 12, 0x284, 0
	setmetatile 3, 9, 0x283, 0
	setmetatile 8, 9, 0x283, 0
	goto Hoenn_MauvilleCity_Gym_Toggle

Hoenn_MauvilleCity_Gym_Switch3::
	goto_if_eq VAR_TEMP_1, 3, Hoenn_MauvilleCity_Gym_Done
	setvar VAR_TEMP_1, 3
	setmetatile 0, 15, 0x283, 0
	setmetatile 4, 12, 0x283, 0
	setmetatile 3, 9, 0x284, 0
	setmetatile 8, 9, 0x283, 0
	goto Hoenn_MauvilleCity_Gym_Toggle

Hoenn_MauvilleCity_Gym_Switch4::
	goto_if_eq VAR_TEMP_1, 4, Hoenn_MauvilleCity_Gym_Done
	setvar VAR_TEMP_1, 4
	setmetatile 0, 15, 0x283, 0
	setmetatile 4, 12, 0x283, 0
	setmetatile 3, 9, 0x283, 0
	setmetatile 8, 9, 0x284, 0
	goto Hoenn_MauvilleCity_Gym_Toggle

Hoenn_MauvilleCity_Gym_Toggle:
	playse SE_UNLOCK
	goto_if_eq VAR_TEMP_2, 1, Hoenn_MauvilleCity_Gym_Default
	setvar VAR_TEMP_2, 1
	setmetatile 4, 6, 0x2a8, 0
	setmetatile 5, 6, 0x2a9, 0
	setmetatile 4, 7, 0x2b0, 0
	setmetatile 5, 7, 0x2b1, 0
	setmetatile 6, 8, 0x2b8, 1
	setmetatile 6, 9, 0x294, 0
	setmetatile 1, 10, 0x2a8, 0
	setmetatile 2, 10, 0x2a9, 0
	setmetatile 4, 10, 0x29a, 0
	setmetatile 5, 10, 0x29b, 0
	setmetatile 6, 10, 0x2c4, 0
	setmetatile 7, 10, 0x29a, 0
	setmetatile 8, 10, 0x29b, 0
	setmetatile 1, 11, 0x2b0, 0
	setmetatile 2, 11, 0x2b1, 0
	setmetatile 3, 11, 0x2b7, 1
	setmetatile 4, 11, 0x2a2, 1
	setmetatile 5, 11, 0x2a3, 1
	setmetatile 7, 11, 0x2a2, 1
	setmetatile 8, 11, 0x2a3, 1
	setmetatile 3, 12, 0x2be, 1
	setmetatile 3, 13, 0x2c3, 1
	setmetatile 4, 13, 0x2a8, 0
	setmetatile 5, 13, 0x2a9, 0
	setmetatile 4, 14, 0x2b0, 0
	setmetatile 5, 14, 0x2b1, 0
	goto Hoenn_MauvilleCity_Gym_Draw

Hoenn_MauvilleCity_Gym_Default:
	setvar VAR_TEMP_2, 0
	setmetatile 4, 6, 0x298, 0
	setmetatile 5, 6, 0x299, 0
	setmetatile 4, 7, 0x2a0, 1
	setmetatile 5, 7, 0x2a1, 1
	setmetatile 6, 8, 0x2b6, 1
	setmetatile 6, 9, 0x2bd, 1
	setmetatile 1, 10, 0x298, 0
	setmetatile 2, 10, 0x299, 0
	setmetatile 4, 10, 0x2aa, 0
	setmetatile 5, 10, 0x2ab, 0
	setmetatile 6, 10, 0x2c3, 1
	setmetatile 7, 10, 0x2aa, 0
	setmetatile 8, 10, 0x2ab, 0
	setmetatile 1, 11, 0x2a0, 1
	setmetatile 2, 11, 0x2a1, 1
	setmetatile 3, 11, 0x2b9, 1
	setmetatile 4, 11, 0x2b2, 0
	setmetatile 5, 11, 0x2b3, 0
	setmetatile 7, 11, 0x2b2, 0
	setmetatile 8, 11, 0x2b3, 0
	setmetatile 3, 12, 0x294, 0
	setmetatile 3, 13, 0x2c4, 0
	setmetatile 4, 13, 0x298, 0
	setmetatile 5, 13, 0x299, 0
	setmetatile 4, 14, 0x2a0, 1
	setmetatile 5, 14, 0x2a1, 1
	goto Hoenn_MauvilleCity_Gym_Draw

Hoenn_MauvilleCity_Gym_Draw:
	special DrawWholeMapView
Hoenn_MauvilleCity_Gym_Done:
	releaseall
	end

HoennGym_Wattson::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_defeated TRAINER_LEADER_WATTSON, HoennGym_Wattson_After
	trainerbattle_double TRAINER_LEADER_WATTSON, HoennGym_Wattson_Intro, HoennGym_Wattson_Loss, HoennGym_Text_Pair, HoennGym_Wattson_Won
	end

HoennGym_Wattson_Won:
	msgbox HoennGym_Text_Wattson, MSGBOX_DEFAULT
	call HoennGym_CheckEight
	releaseall
	end

HoennGym_Wattson_After:
	msgbox HoennGym_Wattson_Text_After, MSGBOX_NPC
	end

HoennGym_Text_Wattson::
	.string "DYNAMO BADGE recorded!$"

HoennGym_Wattson_Intro::
	.string "Two sparks make a circuit!\nLet's light up MAUVILLE!$"
HoennGym_Wattson_Loss::
	.string "What a shock!$"
HoennGym_Wattson_Text_After::
	.string "I still laugh when a switch\nlights up the wrong room!$"
