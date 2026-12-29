Hoenn_ShoalCave_HighTideInnerRoom_MapScripts::
	.byte 0

SeaSignal_Shoal::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_0x40CC, 2, SeaSignal_Hint
	msgbox SeaSignal_ShoalMsg, MSGBOX_DEFAULT
	setvar VAR_0x40CC, 3
	goto SeaSignal_Hint
