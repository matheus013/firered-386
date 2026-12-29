Johto_EcruteakCity_BattleTowerLobby_MapScripts::
	.byte 0

@ Field notes 101
DispatchJohto::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_lt VAR_JOHTO_STORY, 3, DispatchJohto0
	goto_if_eq VAR_0x402D, 0, DispatchJohto1
	goto_if_eq VAR_0x402D, 1, DispatchJohtoFrequency
	goto_if_eq VAR_0x402D, 2, DispatchJohtoDJ
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_SCOUT, DispatchJohtoScout
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, DispatchJohtoAdmin
	goto_if_lt VAR_0x40F8, 3, DispatchJohto2
	goto_if_lt VAR_0x40FD, 3, DispatchJohto3
	goto_if_lt VAR_JOHTO_STORY, 4, DispatchJohto4
	goto DispatchJohtoFinal

DispatchJohto0::
	msgbox DispatchJohto0Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohto0Msg::
	.string "ELM needs you in NEW BARK.\nTake a partner and face SILVER.$"

DispatchJohto1::
	msgbox DispatchJohto1Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohto1Msg::
	.string "Check the MAHOGANY basement.\nSend the signal to GOLDENROD.$"

DispatchJohtoFrequency::
	msgbox ElmTech_Text_Hint, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohtoDJ::
	msgbox ElmRadio_Text_Hint, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohtoScout::
	msgbox DispatchJohtoScoutMsg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohtoScoutMsg::
	.string "ROCKET took GOLDENROD RADIO!\nTake the south stairs on 3F.\pFind the lookout by the stairs\nin the east studio on 5F.$"

DispatchJohtoAdmin::
	msgbox DispatchJohtoAdminMsg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohtoAdminMsg::
	.string "The lookout is gone, but the\nROCKET ADMIN is still on air!\pCheck the back of the east\nstudio on GOLDENROD RADIO 5F.$"

DispatchJohto2::
	msgbox DispatchJohto2Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohto2Msg::
	.string "Visit the OLIVINE lighthouse.\nMedicine comes from CIANWOOD.$"

DispatchJohto3::
	msgbox DispatchJohto3Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohto3Msg::
	.string "ROCKET has a backup relay.\nCheck the RADIO TOWER studios.$"

DispatchJohto4::
	msgbox DispatchJohto4Msg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohto4Msg::
	.string "Check the PC at the lab.\nEight wins open INDIGO PLATEAU.$"
DispatchJohtoFinal::
	msgbox DispatchJohtoFinalMsg, MSGBOX_DEFAULT
	releaseall
	end

DispatchJohtoFinalMsg::
	.string "Check the harbor in OLIVINE.\nSend news to GOLDENROD MART 6F.$"
