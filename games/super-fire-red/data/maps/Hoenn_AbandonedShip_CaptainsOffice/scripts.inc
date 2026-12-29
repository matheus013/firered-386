Hoenn_AbandonedShip_CaptainsOffice_MapScripts::
	.byte 0

SeaSignal_Wreck::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_0x40CC, 1, SeaSignal_Hint
	msgbox SeaSignal_WreckMsg, MSGBOX_DEFAULT
	setvar VAR_0x40CC, 2
	goto SeaSignal_Hint
