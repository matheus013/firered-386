Johto_SSAqua_3F_Corridor_MapScripts::
	.byte 0

AquaBoard_3F::
	lockall
	msgbox AquaBoard_3FRoute, MSGBOX_DEFAULT
	goto AquaBoard_Hint

AquaBoard_3FRoute::
	.string "The deck is to the west.\nGo east to return to 2F.$"
