Johto_SSAqua_1F_Corridor_MapScripts::
	.byte 0

AquaBoard_1F::
	lockall
	msgbox AquaBoard_1FRoute, MSGBOX_DEFAULT
	goto AquaBoard_Hint

AquaBoard_1FRoute::
	.string "Port exit to the north.\nFor 2F, go west.$"
