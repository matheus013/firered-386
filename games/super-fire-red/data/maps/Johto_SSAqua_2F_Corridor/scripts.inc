Johto_SSAqua_2F_Corridor_MapScripts::
	.byte 0

AquaBoard_2F::
	lockall
	msgbox AquaBoard_2FRoute, MSGBOX_DEFAULT
	goto AquaBoard_Hint

AquaBoard_2FRoute::
	.string "East stairs to the CAPTAIN.\nWest stairs back to 1F.$"
