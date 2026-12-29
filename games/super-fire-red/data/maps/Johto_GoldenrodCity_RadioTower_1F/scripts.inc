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
	goto_if_ne VAR_RESULT, YES, RadioDesk_CheckReports
	msgbox HarborClock_Text_Tribute, MSGBOX_DEFAULT
HarborClock_Done:
	release
	end
RadioDesk_CheckReports:
	goto_if_lt VAR_HOENN_STORY, 18, HarborClock_Done
	goto_if_ge VAR_REGIONAL_REPORTS, 4, HarborClock_Done
	release
	goto HarborClock_Guide
HarborClock_Guide:
	goto_if_eq VAR_HOENN_STORY, 18, RadioDesk_Broadcast
	goto_if_lt VAR_HOENN_STORY, 19, RadioDesk_Default
	goto_if_eq VAR_REGIONAL_REPORTS, 0, RadioDesk_Labs
	goto_if_eq VAR_REGIONAL_REPORTS, 1, RadioDesk_Birch
	goto_if_eq VAR_REGIONAL_REPORTS, 2, RadioDesk_Elm
	goto_if_eq VAR_REGIONAL_REPORTS, 3, RadioDesk_Hall
	goto_if_unset FLAG_SYS_GAME_CLEAR, RadioDesk_Default
	goto_if_lt VAR_0x40FD, 3, RadioDesk_Default
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, RadioDesk_Default
	goto_if_lt VAR_SLATEPORT_BULLETIN, 6, RadioDesk_Dock
	goto_if_lt VAR_OLIVINE_BULLETIN, 4, RadioDesk_Light
	goto RadioDesk_Port
RadioDesk_Broadcast:
	msgbox ElmRadio_Text_Hint, MSGBOX_NPC
	end
RadioDesk_Default:
	goto_if_ge VAR_HOENN_STORY, 18, RadioDesk_Quiz
	goto_if_lt VAR_0x402D, 3, RadioDesk_Quiz
	goto_if_defeated TRAINER_JOHTO_ROCKET_ADMIN, RadioDesk_Return
RadioDesk_Quiz:
	msgbox Johto_GoldenrodCity_RadioTower_1F_Text_Hint, MSGBOX_NPC
	end

RadioDesk_Return:
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox RadioDesk_Text_Return, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, RadioDesk_Studio
	goto_if_eq VAR_0x402E, 1, RadioDesk_Calm
	msgbox RadioDesk_Text_Waves, MSGBOX_DEFAULT
	goto RadioDesk_End
RadioDesk_Calm:
	msgbox RadioDesk_Text_Calm, MSGBOX_DEFAULT
	goto RadioDesk_End
RadioDesk_Studio:
	msgbox RadioDesk_Text_Studio, MSGBOX_DEFAULT
RadioDesk_End:
	release
	end

RadioDesk_Text_Return::
	.string "We're back on the air!\pHear the lake report?\nPick NO for studio news.$"

RadioDesk_Text_Waves::
	.string "Red scales in the waves!\pTalk to the fisherman on the\nsouth shore of LAKE OF RAGE.$"

RadioDesk_Text_Calm::
	.string "The lake is calm again!\pTalk to the boy in VIOLET\nabout his school radio show.$"

RadioDesk_Text_Studio::
	.string "Our quiz is on 3F.\pThe DJ on 5F has a show\nabout the DRAGON'S DEN.$"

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

RadioDesk_Labs:
	msgbox RadioDesk_Text_Labs, MSGBOX_NPC
	end

RadioDesk_Text_Labs::
	.string "The aides at ELM and BIRCH labs\nhave reports for you.$"

RadioDesk_Birch:
	msgbox RadioDesk_Text_Birch, MSGBOX_NPC
	end

RadioDesk_Text_Birch::
	.string "Visit the aide in the LAB\nin LITTLEROOT TOWN.$"

RadioDesk_Elm:
	msgbox RadioDesk_Text_Elm, MSGBOX_NPC
	end

RadioDesk_Text_Elm::
	.string "Visit the aide in the LAB\nin NEW BARK TOWN.$"

RadioDesk_Hall:
	msgbox RadioDesk_Text_Hall, MSGBOX_NPC
	end

RadioDesk_Text_Hall::
	.string "Take both reports to the\nHOENN HALL OF FAME.$"

RadioDesk_Dock:
	msgbox RadioDesk_Text_Dock, MSGBOX_NPC
	end

RadioDesk_Text_Dock::
	.string "Ask the pilot on the second\nfloor of SLATEPORT SHIPYARD.$"

RadioDesk_Light:
	msgbox RadioDesk_Text_Light, MSGBOX_NPC
	end

RadioDesk_Text_Light::
	.string "Check on AMPHAROS at the\nOLIVINE LIGHTHOUSE.$"

RadioDesk_Port:
	msgbox RadioDesk_Text_Port, MSGBOX_NPC
	end

RadioDesk_Text_Port::
	.string "Read the sign at the harbor\nin VERMILION CITY.$"
