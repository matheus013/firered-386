Johto_DragonsDen_Cavern_MapScripts::
	.byte 0

DragonRadio_Pier::
	goto_if_ge VAR_0x402F, 2, DragonRadio_PierAfter
	msgbox DragonRadio_Text_Coil, MSGBOX_SIGN
	end

DragonRadio_PierAfter:
	msgbox DragonRadio_Text_Knot, MSGBOX_SIGN
	end

DragonRadio_Text_Coil::
	.string "A coil of rope hangs here.\pThe note reads: Keep one end.\nThrow the other to a swimmer.$"

DragonRadio_Text_Knot::
	.string "A fresh rope hangs here.\pA note from the elder reads:\nWe bring both racers home.$"
