Hoenn_EverGrandeCity_HallOfFame_MapScripts::
	.byte 0

LeagueBook_Inspect::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_ge VAR_HOENN_STORY, 19, LeagueBook_Final
	goto_if_eq VAR_HOENN_STORY, 18, LeagueBook_Tower
	goto_if_lt VAR_HOENN_STORY, 17, LeagueBook_Harbor
	goto_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY, LeagueBook_Missing
	goto_if_not_defeated TRAINER_ELITE_FOUR_PHOEBE, LeagueBook_Missing
	goto_if_not_defeated TRAINER_ELITE_FOUR_GLACIA, LeagueBook_Missing
	goto_if_not_defeated TRAINER_ELITE_FOUR_DRAKE, LeagueBook_Missing
	goto_if_not_defeated TRAINER_LEADER_WALLACE, LeagueBook_Missing
	msgbox LeagueBook_Text_Register, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, LeagueBook_End
	setvar VAR_HOENN_STORY, 18
	playfanfare MUS_LEVEL_UP
	waitfanfare
LeagueBook_Tower:
	msgbox LeagueBook_Text_Tower, MSGBOX_DEFAULT
LeagueBook_End:
	releaseall
	end

LeagueBook_Final:
	msgbox LeagueBook_Text_Final, MSGBOX_DEFAULT
	goto LeagueBook_End

LeagueBook_Harbor:
	msgbox LeagueBook_Text_Harbor, MSGBOX_DEFAULT
	goto LeagueBook_End

LeagueBook_Missing:
	msgbox LeagueBook_Text_Missing, MSGBOX_DEFAULT
	goto LeagueBook_End

LeagueBook_Text_Register::
	.string "Sign the HOENN register as\nCHAMPION, {PLAYER}?$"

LeagueBook_Text_Tower::
	.string "CHAMPION: {PLAYER}\pJoin the DJ on the fifth floor\nof GOLDENROD RADIO TOWER.$"

LeagueBook_Text_Final::
	.string "HOENN CHAMPION: {PLAYER}\pJOHTO and HOENN heard your\nvictory on the same frequency!$"

LeagueBook_Text_Harbor::
	.string "Registration is on hold.\pHelp the convoy reach SLATEPORT.\nAsk BIRCH for your next lead.$"

LeagueBook_Text_Missing::
	.string "Defeat all four ELITE FOUR\nmembers and WALLACE first.$"
