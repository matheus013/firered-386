Johto_SSAqua_B1F_Corridor_MapScripts::
	.byte 0

AquaBoard_B1F::
	lockall
	msgbox AquaBoard_B1FRoute, MSGBOX_DEFAULT
	goto AquaBoard_Hint

AquaBoard_B1FRoute::
	.string "The east stairs lead to 1F.\nExit north on that floor.$"
