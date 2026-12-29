Hoenn_EverGrandeCity_HallOfFame_MapScripts::
	.byte 0

LeagueBook_Inspect::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_ge VAR_HOENN_STORY, 19, LeagueBook_Final
	goto_if_eq VAR_HOENN_STORY, 18, LeagueBook_Tower
	goto_if_lt VAR_HOENN_STORY, 17, LeagueBook_Harbor
	goto_if_not_defeated TRAINER_LEADER_ROXANNE, HoennRecord_RUSTBORO
	goto_if_not_defeated TRAINER_LEADER_BRAWLY, HoennRecord_DEWFORD
	goto_if_not_defeated TRAINER_LEADER_WATTSON, HoennRecord_MAUVILLE
	goto_if_not_defeated TRAINER_LEADER_FLANNERY, HoennRecord_LAVARIDGE
	goto_if_not_defeated TRAINER_LEADER_NORMAN, HoennRecord_PETALBURG
	goto_if_not_defeated TRAINER_LEADER_WINONA, HoennRecord_FORTREE
	goto_if_not_defeated TRAINER_LEADER_TATE_LIZA, HoennRecord_MOSSDEEP
	goto_if_not_defeated TRAINER_LEADER_JUAN, HoennRecord_SOOTOPOLIS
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

	goto_if_eq VAR_REGIONAL_REPORTS, 5, Homecoming_Sea
	goto_if_eq VAR_REGIONAL_REPORTS, 4, Homecoming_Light
	goto_if_eq VAR_REGIONAL_REPORTS, 3, Homecoming_Dedicate
	goto_if_eq VAR_REGIONAL_REPORTS, 2, Homecoming_HallElm
	goto_if_eq VAR_REGIONAL_REPORTS, 1, Homecoming_HallBirch
	msgbox Homecoming_Text_Start, MSGBOX_DEFAULT
	goto LeagueBook_End

Homecoming_HallElm:
	msgbox Homecoming_Text_NeedElm, MSGBOX_DEFAULT
	goto LeagueBook_End
Homecoming_HallBirch:
	msgbox Homecoming_Text_NeedBirch, MSGBOX_DEFAULT
	goto LeagueBook_End

Homecoming_Dedicate:
	msgbox Homecoming_Text_Offer, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Homecoming_AskShip
	setvar VAR_REGIONAL_REPORTS, 4
Homecoming_Light:
	msgbox Homecoming_Text_Light, MSGBOX_DEFAULT
	goto LeagueBook_End

Homecoming_AskShip:
	msgbox Homecoming_Text_Ship, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, LeagueBook_End
	setvar VAR_REGIONAL_REPORTS, 5
Homecoming_Sea:
	msgbox Homecoming_Text_Sea, MSGBOX_DEFAULT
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

Homecoming_NeedElm::
	msgbox Homecoming_Text_NeedElm, MSGBOX_DEFAULT
	release
	end
Homecoming_NeedBirch::
	msgbox Homecoming_Text_NeedBirch, MSGBOX_DEFAULT
	release
	end
Homecoming_After::
	msgbox Homecoming_Text_After, MSGBOX_DEFAULT
	release
	end
Homecoming_Both::
	msgbox Homecoming_Text_Both, MSGBOX_DEFAULT
	release
	end

Homecoming_Text_ElmLog::
	.string "ELM found this in the radio log.\nA child in OLIVINE wrote it.\pI kept the lamp on until Dad\ncame home. Take this to BIRCH's\laide in LITTLEROOT TOWN.$"

Homecoming_Text_BirchLog::
	.string "BIRCH saved a sailor's last\ncall from the fog.\pI can see my little girl's\nlamp! Ask ELM's aide in\lNEW BARK TOWN who lit it.$"

Homecoming_Text_ElmMatch::
	.string "The girl who kept her lamp on\nlived in OLIVINE!\pHer father was on that ship.\nTake both logs to the HOENN\lHALL OF FAME terminal.$"

Homecoming_Text_BirchMatch::
	.string "The sailor who saw the lamp\nwas her father!\pWe have both halves now.\nTake them to the HOENN\lHALL OF FAME terminal.$"

Homecoming_Text_NeedElm::
	.string "Find ELM's aide at the lab\nin NEW BARK TOWN.$"

Homecoming_Text_NeedBirch::
	.string "Find BIRCH's aide at the lab\nin LITTLEROOT TOWN.$"

Homecoming_Text_Both::
	.string "Visit the terminal in the\nHOENN HALL OF FAME.$"

Homecoming_Text_Start::
	.string "HOENN CHAMPION: {PLAYER}\pTwo voices answered your call!\nAsk the aides at the labs in\lNEW BARK and LITTLEROOT.$"

Homecoming_Text_Offer::
	.string "Honor the lighthouse crew?$"

Homecoming_Text_Ship::
	.string "Honor the sailors instead?$"

Homecoming_Text_Light::
	.string "{PLAYER} honors the keepers\nwho lit the way home.\pA child waves from OLIVINE.\nHer father is home at last.$"

Homecoming_Text_Sea::
	.string "{PLAYER} honors the sailors\nwho brought the crew home.\pA child waves from OLIVINE.\nHer father is home at last.$"

Homecoming_Text_After::
	.string "Father and daughter called\ntogether from OLIVINE!\pYour dedication is in the\nHOENN HALL OF FAME.$"

HoennRecord_RUSTBORO:
	msgbox HoennRecord_Text_RUSTBORO, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_RUSTBORO::
	.string "Your HOENN record is missing\nthe RUSTBORO GYM win.$"

HoennRecord_DEWFORD:
	msgbox HoennRecord_Text_DEWFORD, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_DEWFORD::
	.string "Your HOENN record is missing\nthe DEWFORD GYM win.$"

HoennRecord_MAUVILLE:
	msgbox HoennRecord_Text_MAUVILLE, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_MAUVILLE::
	.string "Your HOENN record is missing\nthe MAUVILLE GYM win.$"

HoennRecord_LAVARIDGE:
	msgbox HoennRecord_Text_LAVARIDGE, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_LAVARIDGE::
	.string "Your HOENN record is missing\nthe LAVARIDGE GYM win.$"

HoennRecord_PETALBURG:
	msgbox HoennRecord_Text_PETALBURG, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_PETALBURG::
	.string "Your HOENN record is missing\nthe PETALBURG GYM win.$"

HoennRecord_FORTREE:
	msgbox HoennRecord_Text_FORTREE, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_FORTREE::
	.string "Your HOENN record is missing\nthe FORTREE GYM win.$"

HoennRecord_MOSSDEEP:
	msgbox HoennRecord_Text_MOSSDEEP, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_MOSSDEEP::
	.string "Your HOENN record is missing\nthe MOSSDEEP GYM win.$"

HoennRecord_SOOTOPOLIS:
	msgbox HoennRecord_Text_SOOTOPOLIS, MSGBOX_DEFAULT
	goto LeagueBook_End

HoennRecord_Text_SOOTOPOLIS::
	.string "Your HOENN record is missing\nthe SOOTOPOLIS GYM win.$"
