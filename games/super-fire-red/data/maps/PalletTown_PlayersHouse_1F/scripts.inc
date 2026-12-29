PalletTown_PlayersHouse_1F_MapScripts::
	.byte 0

PalletTown_PlayersHouse_1F_EventScript_Mom::
	lock
	faceplayer
	goto_if_set FLAG_BEAT_RIVAL_IN_OAKS_LAB, PalletTown_PlayersHouse_1F_EventScript_MomHeal
	checkplayergender
	call_if_eq VAR_RESULT, MALE, PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouMale
	call_if_eq VAR_RESULT, FEMALE, PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouFemale
	closemessage
	applymovement LOCALID_MOM, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouMale::
	msgbox PalletTown_PlayersHouse_1F_Text_AllBoysLeaveOakLookingForYou
	return

PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouFemale::
	msgbox PalletTown_PlayersHouse_1F_Text_AllGirlsLeaveOakLookingForYou
	return

PalletTown_PlayersHouse_1F_EventScript_MomHeal::
	msgbox PalletTown_PlayersHouse_1F_Text_YouShouldTakeQuickRest
	closemessage
	call EventScript_OutOfCenterPartyHeal
	msgbox PalletTown_PlayersHouse_1F_Text_LookingGreatTakeCare
	release
	end

@ Displays special text if interacted with from side or back (which are normally inaccessible)
PalletTown_PlayersHouse_1F_EventScript_TV::
	lockall
	goto_if_eq VAR_FACING, DIR_NORTH, PalletTown_PlayersHouse_1F_EventScript_TVScreen
	msgbox PalletTown_PlayersHouse_1F_Text_OopsWrongSide
	releaseall
	end

PalletTown_PlayersHouse_1F_EventScript_TVScreen::
	goto_if_set FLAG_SYS_GAME_CLEAR, PalletNews
	checkplayergender
	call_if_eq VAR_RESULT, MALE, PalletTown_PlayersHouse_1F_EventScript_TVScreenMale
	call_if_eq VAR_RESULT, FEMALE, PalletTown_PlayersHouse_1F_EventScript_TVScreenFemale
	releaseall
	end

PalletTown_PlayersHouse_1F_EventScript_TVScreenMale::
	msgbox PalletTown_PlayersHouse_1F_Text_MovieOnTVFourBoysOnRailroad
	return

PalletTown_PlayersHouse_1F_EventScript_TVScreenFemale::
	msgbox PalletTown_PlayersHouse_1F_Text_MovieOnTVGirlOnBrickRoad
	return

@ The home broadcast is read-only. Keep the film until the first League win.
PalletNews:
	goto_if_eq VAR_0x40D2, 1, PalletNews_Final
	goto_if_ge VAR_JOHTO_STORY, 4, PalletNews_Johto
	goto_if_ge VAR_HOENN_STORY, 19, PalletNews_Hoenn
	goto_if_eq VAR_HOENN_STORY, 18, PalletNews_Tower
	goto_if_ne VAR_JOHTO_STORY, 0, PalletNews_Abroad
	goto_if_ne VAR_HOENN_STORY, 0, PalletNews_Abroad
	msgbox PalletNews_Ferry, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Abroad:
	msgbox PalletNews_Guides, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Tower:
	msgbox PalletNews_Studio, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Hoenn:
	msgbox PalletNews_JohtoLead, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Johto:
	goto_if_ge VAR_HOENN_STORY, 19, PalletNews_Reports
	goto_if_eq VAR_HOENN_STORY, 18, PalletNews_Tower
	goto_if_ne VAR_HOENN_STORY, 0, PalletNews_OnAir
	msgbox PalletNews_HoennLead, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_OnAir:
	msgbox PalletNews_Coach, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Reports:
	goto_if_ge VAR_REGIONAL_REPORTS, 4, PalletNews_Desk
	goto_if_eq VAR_REGIONAL_REPORTS, 3, PalletNews_Hall
	goto_if_eq VAR_REGIONAL_REPORTS, 2, PalletNews_Elm
	goto_if_eq VAR_REGIONAL_REPORTS, 1, PalletNews_Birch
	msgbox PalletNews_Labs, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Elm:
	msgbox Homecoming_Text_NeedElm, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Birch:
	msgbox Homecoming_Text_NeedBirch, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Hall:
	msgbox PalletNews_Return, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Desk:
	msgbox PalletNews_Reporter, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Final:
	goto_if_eq VAR_REGIONAL_REPORTS, 5, PalletNews_Sailors
	msgbox PalletNews_Light, MSGBOX_DEFAULT
	goto PalletNews_End

PalletNews_Sailors:
	msgbox PalletNews_Sea, MSGBOX_DEFAULT
PalletNews_End:
	releaseall
	end

PalletNews_Ferry::
	.string "KANTO welcomes its CHAMPION!\pAt VERMILION, the ferry sails\nto NEW BARK and LITTLEROOT.\pMeet ELM in NEW BARK or help\nBIRCH on ROUTE 101.$"

PalletNews_Guides::
	.string "News from both shores!\pJOHTO: ask at the BATTLE TOWER\nlobby in ECRUTEAK.\pHOENN: check the upstairs desk\nat a POKéMON CENTER.$"

PalletNews_Studio::
	.string "EVER GRANDE has signed off.\pJoin the DJ on 5F of the\nGOLDENROD RADIO TOWER.$"

PalletNews_JohtoLead::
	.string "HOENN is cheering! JOHTO is\nwaiting for its champion.\pAsk at the BATTLE TOWER lobby\nin ECRUTEAK for your next step.$"

PalletNews_HoennLead::
	.string "JOHTO sent us the results!\pBIRCH needs help on ROUTE 101.\nSail from VERMILION to\lLITTLEROOT.$"

PalletNews_Coach::
	.string "JOHTO is on the air. HOENN\nis next!\pVisit the upstairs desk in\na HOENN POKéMON CENTER.$"

PalletNews_Labs::
	.string "ELM and BIRCH want to compare\ntheir field notes.\pMeet their aides in NEW BARK\nand LITTLEROOT.$"

PalletNews_Return::
	.string "Both reports are ready!\pUse the terminal in the HALL\nOF FAME at EVER GRANDE.$"

PalletNews_Reporter::
	.string "GOLDENROD needs a field team.\pMeet the reporter on 6F of\nthe DEPARTMENT STORE.$"

PalletNews_Light::
	.string "The OLIVINE light fills the\nscreen. PALLET is watching.\pMOM: I knew that was your\nvoice on the radio!$"

PalletNews_Sea::
	.string "Sailors wave from the deck.\nPALLET waves back.\pMOM: All that way, and I could\nstill hear you from home!$"
