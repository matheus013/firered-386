Johto_RocketHideout_B1F_MapScripts::
	.byte 0

JohtoRelay_Panel::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_ge VAR_0x402D, 2, JohtoRelay_Quiet
	setvar VAR_0x402D, 1
	msgbox JohtoRelay_Text_Frequency, MSGBOX_DEFAULT
	releaseall
	end

JohtoRelay_Quiet::
	msgbox JohtoRelay_Text_Quiet, MSGBOX_DEFAULT
	releaseall
	end

JohtoRelay_Text_Frequency::
	.string "TEAM ROCKET relay: 91.3 MHz.\nFind the technician on B3F.$"

JohtoRelay_Text_Quiet::
	.string "Relay offline. GOLDENROD is\nback on the air!$"
