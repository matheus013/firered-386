Hoenn_TerraCave_End_MapScripts::
	.byte 0

SeaSignal_Terra::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_0x40CC, 3, SeaSignal_Hint
	msgbox SeaSignal_TerraMsg, MSGBOX_DEFAULT
	setvar VAR_0x40CC, 4
	goto SeaSignal_Hint
