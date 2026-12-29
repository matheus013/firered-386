Hoenn_MarineCave_End_MapScripts::
	.byte 0

SeaSignal_Marine::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_0x40CC, 4, SeaSignal_Hint
	msgbox SeaSignal_MarineMsg, MSGBOX_DEFAULT
	setvar VAR_0x40CC, 5
	goto SeaSignal_Hint
