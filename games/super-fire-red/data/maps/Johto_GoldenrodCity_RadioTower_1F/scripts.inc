Johto_GoldenrodCity_RadioTower_1F_MapScripts::
	.byte 0

Johto_GoldenrodCity_RadioTower_1F_Guide::
	goto_if_ne VAR_SLATEPORT_BULLETIN, 6, HarborClock_Guide
	goto_if_ne VAR_OLIVINE_BULLETIN, 4, HarborClock_Guide
	goto_if_lt VAR_VERMILION_BULLETIN, 3, HarborClock_Guide
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_VERMILION_BULLETIN, 5, HarborClock_Replay
	goto_if_eq VAR_VERMILION_BULLETIN, 4, HarborClock_Award
	msgbox HarborClock_Text_Tribute, MSGBOX_DEFAULT
	setvar VAR_VERMILION_BULLETIN, 4
HarborClock_Award:
	additem ITEM_PP_MAX
	goto_if_eq VAR_RESULT, FALSE, HarborClock_Full
	setvar VAR_VERMILION_BULLETIN, 5
	msgbox HarborClock_Text_Award, MSGBOX_DEFAULT
	goto HarborClock_Done
HarborClock_Full:
	msgbox HarborClock_Text_Full, MSGBOX_DEFAULT
	goto HarborClock_Done
HarborClock_Replay:
	msgbox HarborClock_Text_Play, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, HarborClock_Done
	msgbox HarborClock_Text_Tribute, MSGBOX_DEFAULT
HarborClock_Done:
	release
	end
HarborClock_Guide:
	msgbox Johto_GoldenrodCity_RadioTower_1F_Text_Hint, MSGBOX_NPC
	end

Johto_GoldenrodCity_RadioTower_1F_Text_Hint::
	.string "This is GOLDENROD RADIO!\nOur quiz studio is upstairs.$"

HarborClock_Text_Tribute::
	.string "GOLDENROD RADIO\nOur last bulletin!\pA faulty radio kept sending\nthe old SLATEPORT buoy code.\pOLIVINE lit the way. A tug\nbrought BLUE to VERMILION.\pThree ports salute you,\n{PLAYER}!$"

HarborClock_Text_Award::
	.string "All three crews sent you\na PP MAX. Thank you!$"

HarborClock_Text_Full::
	.string "Make room for a PP MAX\nand come back to claim it.$"

HarborClock_Text_Play::
	.string "Play the tribute from\nthe three ports again?$"
