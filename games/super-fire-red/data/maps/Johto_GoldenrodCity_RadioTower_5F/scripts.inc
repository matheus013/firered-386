Johto_GoldenrodCity_RadioTower_5F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, JohtoInvasion_Refresh
	.byte 0

JohtoInvasion_Refresh::
	setflag FLAG_TEMP_1
	setflag FLAG_TEMP_2
	goto_if_lt VAR_0x402D, 3, JohtoInvasion_End
	goto_if_defeated TRAINER_JOHTO_ROCKET_ADMIN, JohtoInvasion_End
	clearflag FLAG_TEMP_2
	goto_if_defeated TRAINER_JOHTO_ROCKET_SCOUT, JohtoInvasion_End
	clearflag FLAG_TEMP_1
JohtoInvasion_End:
	end

JohtoRelay_Host::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_0x402D, 2, JohtoRelay_Static
	goto_if_ge VAR_0x402D, 3, JohtoRelay_Air
	msgbox JohtoRelay_Text_Thanks, MSGBOX_DEFAULT
	giveitem ITEM_NUGGET
	goto_if_eq VAR_RESULT, FALSE, JohtoRelay_Full
	setvar VAR_0x402D, 3
	call JohtoInvasion_Alert
	release
	end

JohtoRelay_Static::
	msgbox JohtoRelay_Text_Static, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Full::
	msgbox JohtoRelay_Text_Full, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Air::
	goto_if_defeated TRAINER_JOHTO_ROCKET_ADMIN, JohtoInvasion_Safe
	call JohtoInvasion_Alert
	release
	end

JohtoInvasion_Alert::
	msgbox JohtoInvasion_Text_Alert, MSGBOX_DEFAULT
	return

JohtoInvasion_Safe::
	goto_if_eq VAR_0x402F, 0, DragonRadio_Start
	goto_if_eq VAR_0x402F, 1, DragonRadio_Repeat
	goto_if_eq VAR_0x402F, 2, DragonRadio_Report
	goto_if_lt VAR_HOENN_STORY, 17, CoastDJ_Resume
	goto_if_eq VAR_0x40FC, 0, CoastDJ_Request
	goto_if_eq VAR_0x40FC, 1, CoastDJ_Test
	goto_if_eq VAR_0x40FC, 2, BeaconDJ_Tower
	goto_if_eq VAR_0x40FC, 3, BeaconDJ_Lab
	goto_if_ge VAR_HOENN_STORY, 19, LeagueCast_Replay
	goto_if_eq VAR_HOENN_STORY, 18, LeagueCast_Check
	goto_if_defeated TRAINER_LEADER_WALLACE, LeagueGuide_Record
	msgbox CoastDJ_Text_Live, MSGBOX_DEFAULT
	release
	end

CoastDJ_Resume::
	msgbox JohtoRelay_Text_Air, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Text_Static::
	.string "Static from MAHOGANY! Check\nunder the shop there.$"

JohtoRelay_Text_Thanks::
	.string "We can broadcast again!\nThis is for you.$"

JohtoRelay_Text_Full::
	.string "Make room in your BAG and\ncome back for your gift.$"

JohtoRelay_Text_Air::
	.string "Live from GOLDENROD, this\nsong is for MAHOGANY!$"

JohtoInvasion_Scout::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_0x402D, 3, JohtoInvasion_Done
	goto_if_defeated TRAINER_JOHTO_ROCKET_SCOUT, JohtoInvasion_Done
	trainerbattle_double TRAINER_JOHTO_ROCKET_SCOUT, JohtoInvasion_Text_Scout, JohtoInvasion_Text_ScoutLost, JohtoInvasion_Text_Pair, JohtoInvasion_ScoutWon
	end

JohtoInvasion_ScoutWon::
	setflag FLAG_TEMP_1
	removeobject 2
	release
	end

JohtoInvasion_Admin::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_0x402D, 3, JohtoInvasion_Done
	goto_if_defeated TRAINER_JOHTO_ROCKET_ADMIN, JohtoInvasion_Done
	goto_if_defeated TRAINER_JOHTO_ROCKET_SCOUT, JohtoInvasion_Challenge
	msgbox JohtoInvasion_Text_Busy, MSGBOX_DEFAULT
JohtoInvasion_Done:
	release
	end

JohtoInvasion_Challenge::
	trainerbattle_double TRAINER_JOHTO_ROCKET_ADMIN, JohtoInvasion_Text_Admin, JohtoInvasion_Text_AdminLost, JohtoInvasion_Text_Pair, JohtoInvasion_AdminWon
	end

JohtoInvasion_AdminWon::
	setflag FLAG_TEMP_2
	removeobject 3
	msgbox JohtoInvasion_Text_Clear, MSGBOX_DEFAULT
	release
	end

JohtoInvasion_Text_Alert::
	.string "ROCKET took the east studio!\nUse the south stairs on 3F.$"

JohtoInvasion_Text_Scout::
	.string "No entry! Our boss is taking\nover the airwaves!$"

JohtoInvasion_Text_ScoutLost::
	.string "The boss is in the back!$"

JohtoInvasion_Text_Busy::
	.string "My lookout is by the stairs.\nGet past him first!$"

JohtoInvasion_Text_Admin::
	.string "You cut our relay. Now every\nradio will carry my orders!$"

JohtoInvasion_Text_AdminLost::
	.string "My microphone went dead!$"

JohtoInvasion_Text_Clear::
	.string "The east studio is secure.\nThe DJ is back on the air!$"

JohtoInvasion_Text_Pair::
	.string "Come back with two POKéMON\nready to fight!$"

DragonRadio_Start::
	setvar VAR_0x402F, 1
	msgbox DragonRadio_Text_Start, MSGBOX_DEFAULT
	release
	end

DragonRadio_Repeat::
	msgbox DragonRadio_Text_Repeat, MSGBOX_DEFAULT
	release
	end

DragonRadio_Report::
	setvar VAR_0x402F, 3
	msgbox DragonRadio_Text_Report, MSGBOX_DEFAULT
	release
	end

DragonRadio_Text_Start::
	.string "ROCKET called kindness weak.\p"
	.string "For our next show, ask the\nelder at the DRAGON'S DEN\lshrine what strength means.$"

DragonRadio_Text_Repeat::
	.string "Surf north of BLACKTHORN to\nreach the DRAGON'S DEN shrine.$"

DragonRadio_Text_Report::
	.string "We're live! A lesson from\nthe DRAGON'S DEN...\p"
	.string "Real strength is protecting\neven a rival in danger!$"

CoastDJ_Request::
	msgbox CoastDJ_Text_Request, MSGBOX_DEFAULT
	release
	end

CoastDJ_Test::
	msgbox CoastDJ_Text_Test, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, CoastDJ_Wrong
	msgbox CoastDJ_Text_Link, MSGBOX_DEFAULT
	giveitem ITEM_PP_MAX
	goto_if_eq VAR_RESULT, FALSE, JohtoRelay_Full
	setvar VAR_0x40FC, 2
	release
	end

CoastDJ_Wrong::
	msgbox CoastDJ_Text_Wrong, MSGBOX_DEFAULT
	release
	end

CoastDJ_Text_Request::
	.string "The SLATEPORT fleet is safe!\nCan we relay its rescue code?\pAsk the scientist on 2F of\nthe MOSSDEEP SPACE CENTER.$"

CoastDJ_Text_Test::
	.string "We are on air! Do two flashes\nmark the safe passage?$"

CoastDJ_Text_Wrong::
	.string "Wait! Three flashes mean reef.\nLet's try the bulletin again.$"

CoastDJ_Text_Link::
	.string "Two flashes! Both coasts can\nhear our warning now.\pThe fleet sent you a PP MAX!$"

CoastDJ_Text_Live::
	.string "JOHTO and HOENN coast report!\nTwo flashes mean safe waters.$"

BeaconDJ_Tower::
	msgbox BeaconDJ_Text_Tower, MSGBOX_DEFAULT
	release
	end

BeaconDJ_Lab::
	msgbox BeaconDJ_Text_Lab, MSGBOX_DEFAULT
	release
	end

BeaconDJ_Text_Tower::
	.string "A ship lost its radio in fog!\pAsk the keeper on 3F of the\nOLIVINE LIGHTHOUSE for help.$"

BeaconDJ_Text_Lab::
	.string "Two lights in the fog!\pThe sailor west of the OLIVINE\nlighthouse sails to LILYCOVE.\pSurf east and see the scientist\non 2F of MOSSDEEP SPACE CENTER.$"

LeagueCast_Sign::
	msgbox LeagueCast_Text_Sign, MSGBOX_DEFAULT
	release
	end

LeagueCast_Check::
	goto_if_lt VAR_0x40FD, 3, LeagueCast_Static
	goto_if_not_defeated TRAINER_JOHTO_FALKNER, JohtoRecord_VIOLET
	goto_if_not_defeated TRAINER_JOHTO_BUGSY, JohtoRecord_AZALEA
	goto_if_not_defeated TRAINER_JOHTO_WHITNEY, JohtoRecord_GOLDENROD
	goto_if_not_defeated TRAINER_JOHTO_MORTY, JohtoRecord_ECRUTEAK
	goto_if_not_defeated TRAINER_JOHTO_CHUCK, JohtoRecord_CIANWOOD
	goto_if_not_defeated TRAINER_JOHTO_JASMINE, JohtoRecord_OLIVINE
	goto_if_not_defeated TRAINER_JOHTO_PRYCE, JohtoRecord_MAHOGANY
	goto_if_not_defeated TRAINER_JOHTO_CLAIR, JohtoRecord_BLACKTHORN
	msgbox LeagueCast_Text_Ready, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, LeagueCast_End
	closemessage
	playse SE_PIN
	delay 24
	setvar VAR_HOENN_STORY, 19
LeagueCast_Replay:
	msgbox LeagueBook_Text_Final, MSGBOX_DEFAULT
	goto_if_eq VAR_REGIONAL_REPORTS, 1, Homecoming_NeedBirch
	goto_if_eq VAR_REGIONAL_REPORTS, 2, Homecoming_NeedElm
	goto_if_eq VAR_REGIONAL_REPORTS, 3, Homecoming_Both
	goto_if_ge VAR_REGIONAL_REPORTS, 4, Homecoming_After
	msgbox RadioDesk_Text_Labs, MSGBOX_DEFAULT
LeagueCast_End:
	release
	end

LeagueCast_Static:
	goto_if_eq VAR_0x40FD, 1, LeagueGuide_Magma
	goto_if_eq VAR_0x40FD, 2, Backup_Dock
	msgbox LeagueCast_Text_Static, MSGBOX_DEFAULT
	release
	end

@ Both lab aides offer directions without starting events or giving rewards.
LeagueGuide::
	goto_if_ge VAR_HOENN_STORY, 19, LeagueCast_Replay
	goto_if_eq VAR_0x402D, 0, ElmRelay
	goto_if_eq VAR_0x402D, 1, ElmTech
	goto_if_eq VAR_0x402D, 2, ElmRadio
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_SCOUT, ElmScout
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, ElmAdmin
	goto_if_eq VAR_0x402F, 0, ElmShow
	goto_if_eq VAR_0x402F, 1, ElmElder
	goto_if_eq VAR_0x402F, 2, ElmReturn
	goto_if_eq VAR_0x40FC, 0, CoastDJ_Request
	goto_if_eq VAR_0x40FC, 1, ElmRadio
	goto_if_eq VAR_0x40FC, 2, BeaconDJ_Tower
	goto_if_eq VAR_0x40FC, 3, BeaconDJ_Lab
	goto_if_lt VAR_0x40FD, 3, LeagueCast_Static
	goto_if_ge VAR_HOENN_STORY, 18, ElmRadio
LeagueGuide_Record:
	goto_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY, LeagueGuide_Battle
	goto_if_not_defeated TRAINER_ELITE_FOUR_PHOEBE, LeagueGuide_Battle
	goto_if_not_defeated TRAINER_ELITE_FOUR_GLACIA, LeagueGuide_Battle
	goto_if_not_defeated TRAINER_ELITE_FOUR_DRAKE, LeagueGuide_Battle
	goto_if_defeated TRAINER_LEADER_WALLACE, LeagueCast_Sign
LeagueGuide_Battle:
	msgbox LeagueGuide_Text_Battle, MSGBOX_DEFAULT
	release
	end

LeagueGuide_Magma:
	msgbox LeagueGuide_Text_Magma, MSGBOX_DEFAULT
	release
	end

LeagueGuide_Text_Battle::
	.string "Challenge the ELITE FOUR and\nWALLACE at EVER GRANDE CITY!$"

LeagueGuide_Text_Magma::
	.string "Tune the 4F MAGMA HIDEOUT\nreceiver to 91.3 MHz!$"

LeagueCast_Text_Sign::
	.string "Sign the terminal at the back\nof the HOENN HALL OF FAME!$"

LeagueCast_Text_Ready::
	.string "Both regions are listening!\nAnnounce your victory now?$"

LeagueCast_Text_Static::
	.string "Static again! Check the ROCKET\nrelay under MAHOGANY, B3F.$"

JohtoRecord_VIOLET:
	msgbox JohtoRecord_Text_VIOLET, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_VIOLET::
	.string "Your JOHTO record is missing\nthe VIOLET GYM win.$"

JohtoRecord_AZALEA:
	msgbox JohtoRecord_Text_AZALEA, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_AZALEA::
	.string "Your JOHTO record is missing\nthe AZALEA GYM win.$"

JohtoRecord_GOLDENROD:
	msgbox JohtoRecord_Text_GOLDENROD, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_GOLDENROD::
	.string "Your JOHTO record is missing\nthe GOLDENROD GYM win.$"

JohtoRecord_ECRUTEAK:
	msgbox JohtoRecord_Text_ECRUTEAK, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_ECRUTEAK::
	.string "Your JOHTO record is missing\nthe ECRUTEAK GYM win.$"

JohtoRecord_CIANWOOD:
	msgbox JohtoRecord_Text_CIANWOOD, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_CIANWOOD::
	.string "Your JOHTO record is missing\nthe CIANWOOD GYM win.$"

JohtoRecord_OLIVINE:
	msgbox JohtoRecord_Text_OLIVINE, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_OLIVINE::
	.string "Your JOHTO record is missing\nthe OLIVINE GYM win.$"

JohtoRecord_MAHOGANY:
	msgbox JohtoRecord_Text_MAHOGANY, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_MAHOGANY::
	.string "Your JOHTO record is missing\nthe MAHOGANY GYM win.$"

JohtoRecord_BLACKTHORN:
	msgbox JohtoRecord_Text_BLACKTHORN, MSGBOX_DEFAULT
	goto LeagueCast_End

JohtoRecord_Text_BLACKTHORN::
	.string "Your JOHTO record is missing\nthe BLACKTHORN GYM win.$"
