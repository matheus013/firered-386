Hoenn_Underwater_SealedChamber_MapScripts::
	.byte 0

@ Field notes 101
EchoAir::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_eq VAR_0x40D1, 3, EchoAirAfter
	goto EchoAirBefore
EchoAirBefore::
	msgbox EchoAirBeforeMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoAirBeforeMsg::
	.string "Air bubbles rise to the roof.\nPress B to surface here.$"
EchoAirAfter::
	msgbox EchoAirAfterMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoAirAfterMsg::
	.string "A string of bubbles traces\nthree circles in the sand.$"
