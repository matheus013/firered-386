Johto_RocketHideout_B3F_MapScripts::
	.byte 0

JohtoRelay_Technician::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x402D, 0, JohtoRelay_NeedCode
	goto_if_ge VAR_0x402D, 2, JohtoRelay_Restored
	msgbox JohtoRelay_Text_Prompt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, JohtoRelay_Leave
	setvar VAR_0x402D, 2
	playse SE_SWITCH
JohtoRelay_Restored:
	msgbox JohtoRelay_Text_Studio, MSGBOX_DEFAULT
JohtoRelay_Leave:
	release
	end

JohtoRelay_NeedCode::
	msgbox JohtoRelay_Text_Panel, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Text_Prompt::
	.string "Cut the TEAM ROCKET signal\nat 91.3 MHz?$"

JohtoRelay_Text_Studio::
	.string "Signal cut! Visit the host on\n5F of the RADIO TOWER.$"

JohtoRelay_Text_Panel::
	.string "I need the frequency from\nthe panel by the B1F entry.$"
