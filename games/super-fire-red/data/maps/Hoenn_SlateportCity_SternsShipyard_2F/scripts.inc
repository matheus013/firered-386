Hoenn_SlateportCity_SternsShipyard_2F_MapScripts::
	.byte 0

Hoenn_SlateportCity_SternsShipyard_2F_Navigator::
	goto_if_eq VAR_HOENN_STORY, 16, SkyRelay_Confirm
	goto_if_ge VAR_HOENN_STORY, 17, SkyRelay_Harbor
	goto_if_eq VAR_HOENN_STORY, 6, Hoenn_Beacon_Check
	goto_if_eq VAR_HOENN_STORY, 7, Hoenn_Scouts_Sailor
	goto_if_eq VAR_HOENN_STORY, 8, Hoenn_Scouts_Hiker
	goto_if_eq VAR_HOENN_STORY, 9, Hoenn_Survey_Summit
	goto_if_eq VAR_HOENN_STORY, 10, Hoenn_Survey_Vent
	msgbox Hoenn_SlateportCity_SternsShipyard_2F_Text_Navigator, MSGBOX_NPC
	end

Hoenn_SlateportCity_SternsShipyard_2F_Pilot::
	goto_if_unset FLAG_SYS_GAME_CLEAR, Bulletin_TravelTip
	goto_if_lt VAR_HOENN_STORY, 19, Bulletin_TravelTip
	goto_if_lt VAR_0x40FD, 3, Bulletin_TravelTip
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, Bulletin_TravelTip
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_SLATEPORT_BULLETIN, 6, Bulletin_Replay
	goto_if_eq VAR_SLATEPORT_BULLETIN, 5, Bulletin_Reward
	goto_if_eq VAR_SLATEPORT_BULLETIN, 4, Bulletin_Tune
	goto_if_eq VAR_SLATEPORT_BULLETIN, 2, Bulletin_FindMuseum
	goto_if_eq VAR_SLATEPORT_BULLETIN, 3, Bulletin_FindMarket
	goto_if_eq VAR_SLATEPORT_BULLETIN, 1, Bulletin_Search
	msgbox Bulletin_Text_Intro, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Bulletin_End
	setvar VAR_SLATEPORT_BULLETIN, 1
Bulletin_Search:
	msgbox Bulletin_Text_Search, MSGBOX_DEFAULT
	goto Bulletin_End
Bulletin_FindMuseum:
	msgbox Bulletin_Text_FindMuseum, MSGBOX_DEFAULT
	goto Bulletin_End
Bulletin_FindMarket:
	msgbox Bulletin_Text_FindMarket, MSGBOX_DEFAULT
	goto Bulletin_End
Bulletin_Tune:
	msgbox Bulletin_Text_Tune, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Bulletin_Static
	msgbox Bulletin_Text_Confirm, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Bulletin_End
	setvar VAR_SLATEPORT_BULLETIN, 5
Bulletin_Reward:
	additem ITEM_MAX_REPEL, 2
	goto_if_eq VAR_RESULT, FALSE, Bulletin_Full
	setvar VAR_SLATEPORT_BULLETIN, 6
	msgbox Bulletin_Text_Reward, MSGBOX_DEFAULT
	goto Bulletin_End
Bulletin_Static:
	msgbox Bulletin_Text_Static, MSGBOX_DEFAULT
	goto Bulletin_End
Bulletin_Full:
	msgbox Bulletin_Text_Full, MSGBOX_DEFAULT
	goto Bulletin_End
Bulletin_Replay:
	msgbox Bulletin_Text_Replay, MSGBOX_DEFAULT
Bulletin_End:
	release
	end
Bulletin_TravelTip:
	msgbox Hoenn_SlateportCity_SternsShipyard_2F_Text_Pilot, MSGBOX_NPC
	end

Hoenn_SlateportCity_SternsShipyard_2F_Text_Navigator::
	.string "SEAFLOOR CAVERN is below\nROUTE 128. Dive to find it.$"

Hoenn_SlateportCity_SternsShipyard_2F_Text_Pilot::
	.string "Heading for SOOTOPOLIS?\nDive at the ring on ROUTE 126.$"

Hoenn_Beacon_Check::
	lock
	faceplayer
	msgbox Hoenn_Beacon_Text_Check, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Hoenn_Beacon_Retry
	additem ITEM_DIVE_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Beacon_Full
	setvar VAR_HOENN_STORY, 7
	msgbox Hoenn_Beacon_Text_Clear, MSGBOX_DEFAULT
	msgbox Hoenn_Scouts_Text_Sailor, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Retry::
	msgbox Hoenn_Beacon_Text_Retry, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Full::
	msgbox Hoenn_Beacon_Text_Full, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Text_Check::
	.string "I see three flashes. Should I\nguide the ships that way?$"

Hoenn_Beacon_Text_Clear::
	.string "We followed the double flash!\nAll ships are safe.\pTake these 3 DIVE BALLS for\nsaving our crews!$"

Hoenn_Beacon_Text_Retry::
	.string "But that leads to the rocks!\nCheck with our engineer on 1F.$"

Hoenn_Beacon_Text_Full::
	.string "Make room for 3 DIVE BALLS.\nThen confirm the signal again.$"

Hoenn_Scouts_Aqua::
	goto_if_lt VAR_HOENN_STORY, 7, Hoenn_Scouts_Busy
	goto_if_ge VAR_HOENN_STORY, 9, Hoenn_Scouts_Safe
	goto_if_eq VAR_HOENN_STORY, 8, Hoenn_Scouts_Hiker
	trainerbattle_double TRAINER_HOENN_AQUA_SCOUT, Hoenn_Scouts_Text_AquaStart, Hoenn_Scouts_Text_AquaLoss, Hoenn_Scouts_Text_Pair, Hoenn_Scouts_AquaWon
	end

Hoenn_Scouts_AquaWon::
	setvar VAR_HOENN_STORY, 8
	msgbox Hoenn_Scouts_Text_Hiker, MSGBOX_DEFAULT
	release
	end

Hoenn_Scouts_Magma::
	goto_if_lt VAR_HOENN_STORY, 7, Hoenn_Scouts_Busy
	goto_if_eq VAR_HOENN_STORY, 7, Hoenn_Scouts_Sailor
	goto_if_ge VAR_HOENN_STORY, 9, Hoenn_Scouts_Safe
	trainerbattle_double TRAINER_HOENN_MAGMA_SCOUT, Hoenn_Scouts_Text_MagmaStart, Hoenn_Scouts_Text_MagmaLoss, Hoenn_Scouts_Text_Pair, Hoenn_Scouts_MagmaWon
	end

Hoenn_Scouts_MagmaWon::
	setvar VAR_HOENN_STORY, 9
	msgbox Hoenn_Scouts_Text_Safe, MSGBOX_DEFAULT
	msgbox Hoenn_Survey_Text_Summit, MSGBOX_DEFAULT
	release
	end

Hoenn_Scouts_Sailor::
	msgbox Hoenn_Scouts_Text_Sailor, MSGBOX_NPC
	end

Hoenn_Scouts_Hiker::
	msgbox Hoenn_Scouts_Text_Hiker, MSGBOX_NPC
	end

Hoenn_Scouts_Busy::
	msgbox Hoenn_Scouts_Text_Busy, MSGBOX_NPC
	end

Hoenn_Scouts_Safe::
	goto_if_eq VAR_HOENN_STORY, 9, Hoenn_Survey_Summit
	goto_if_eq VAR_HOENN_STORY, 10, Hoenn_Survey_Vent
	msgbox Hoenn_Scouts_Text_Safe, MSGBOX_NPC
	end

Hoenn_Survey_Summit::
	msgbox Hoenn_Survey_Text_Summit, MSGBOX_NPC
	end

Hoenn_Survey_Vent::
	msgbox Hoenn_Survey_Text_Vent, MSGBOX_NPC
	end

Hoenn_Survey_Text_Summit::
	.string "Take the ROUTE 112 cable car\nto the top of MT. CHIMNEY.\pAsk the scientist there to\ncheck the pressure first.$"

Hoenn_Survey_Text_Vent::
	.string "With the pressure readings,\ndive on ROUTE 128.\pFind the engineer deep in\nSEAFLOOR CAVERN.$"

Hoenn_Scouts_Text_Sailor::
	.string "That sailor on the left had\nthe decoy beacon!$"

Hoenn_Scouts_Text_Hiker::
	.string "The hiker beside me stole\nthe survey charts!$"

Hoenn_Scouts_Text_Busy::
	.string "Just checking the cargo.$"

Hoenn_Scouts_Text_Pair::
	.string "Bring two healthy POKéMON!$"

Hoenn_Scouts_Text_AquaStart::
	.string "I planted the beacon for AQUA!\nYou ruined my diversion!$"

Hoenn_Scouts_Text_AquaLoss::
	.string "So much for my disguise!$"

Hoenn_Scouts_Text_MagmaStart::
	.string "MAGMA needs those charts to\nreach SEAFLOOR CAVERN!$"

Hoenn_Scouts_Text_MagmaLoss::
	.string "Fine! Take the charts back!$"

Hoenn_Scouts_Text_Safe::
	.string "The crew has the charts again.\nOur plan is sunk.$"

SkyRelay_Confirm::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox SkyRelay_Text_Confirm, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, SkyRelay_Wrong
	additem ITEM_PP_UP, 1
	goto_if_eq VAR_RESULT, FALSE, SkyRelay_Full
	setvar VAR_HOENN_STORY, 17
	msgbox SkyRelay_Text_Reward, MSGBOX_DEFAULT
	release
	end

SkyRelay_Wrong::
	msgbox SkyRelay_Text_Wrong, MSGBOX_DEFAULT
	release
	end

SkyRelay_Full::
	msgbox SkyRelay_Text_Full, MSGBOX_DEFAULT
	release
	end

SkyRelay_Text_Confirm::
	.string "The convoy is waiting. Should\nI send three flashes?$"

SkyRelay_Text_Wrong::
	.string "That sends them to the reef!\nCheck the SPACE CENTER report.$"

SkyRelay_Text_Full::
	.string "Make room for a PP UP,\nthen confirm the signal.$"

SkyRelay_Text_Reward::
	.string "Two flashes! The last ship\nmade it past the reef.\pThe crew sent you a PP UP.\nThanks for bringing them home!$"

SkyRelay_Harbor::
	goto_if_set FLAG_FOUGHT_DEOXYS, ShipLog_Final
	goto_if_set FLAG_ENABLE_SHIP_BIRTH_ISLAND, ShipLog_Ferry
	goto_if_lt VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F, 5, ShipLog_Celio
	msgbox ShipLog_Text_Mossdeep, MSGBOX_NPC
	end

ShipLog_Celio::
	msgbox ShipLog_Text_Celio, MSGBOX_NPC
	end

ShipLog_Ferry::
	msgbox ShipLog_Text_Ferry, MSGBOX_NPC
	end

ShipLog_Final::
	msgbox ShipLog_Text_Final, MSGBOX_NPC
	end

ShipLog_Text_Celio::
	.string "Our crew saw a meteor!\nHelp CELIO on ONE ISLAND get\lyour RAINBOW PASS first.$"

ShipLog_Text_Mossdeep::
	.string "I sent the ship's log to the\nSPACE CENTER in MOSSDEEP.\pAsk the team on 1F about\nthe meteor we saw at sea.$"

ShipLog_Text_Ferry::
	.string "Sail from VERMILION to\nBIRTH ISLAND.\pFollow the stone in as few\nsteps as you can!$"

ShipLog_Text_Final::
	.string "So that flash was DEOXYS!\nI'll add your discovery to\lthe ship's log.$"

Bulletin_Text_Intro::
	.string "Our buoy is here, unplugged.\nWho is sending its signal?\pHelp SILVER track the source?$"

Bulletin_Text_Search::
	.string "Read the signs at the MARKET\nand the OCEANIC MUSEUM.\pBring both clues or help the\nsailor on the beach.$"

Bulletin_Text_Market::
	.string "SLATEPORT MARKET\nCargo radio code: 91.\pRead the MUSEUM sign for\nthe last digit.$"

Bulletin_Text_Museum::
	.string "OCEANIC MUSEUM\nCargo channel ends in 7.\pThe MARKET sign has the\nfirst two digits.$"

Bulletin_Text_FindMuseum::
	.string "Look at the sign outside\nthe OCEANIC MUSEUM.$"

Bulletin_Text_FindMarket::
	.string "Try the MARKET sign in\nthe south of town.$"

Bulletin_Text_Tune::
	.string "SILVER found two channels.\nTry 97.1 MHz?$"

Bulletin_Text_Confirm::
	.string "Try 91.7 MHz instead?$"

Bulletin_Text_Static::
	.string "Only static. Start with\nthe two MARKET digits.$"

Bulletin_Text_Full::
	.string "The crew is safe! Clear room\nfor two MAX REPELS and return.$"

Bulletin_Text_Reward::
	.string "A freighter used our old code!\nSILVER guided it home.\pThe crew sent two MAX REPELS\nfor you!$"

Bulletin_Text_Replay::
	.string "GOLDENROD RADIO reports the\nfreighter is safe in port!\pCheck on the crew at the\nOLIVINE LIGHTHOUSE.$"
