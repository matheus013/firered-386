Hoenn_SeafloorCavern_Room8_MapScripts::
	.byte 0

Seafloor_PressureGauge::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_lt VAR_HOENN_STORY, 10, Seafloor_GaugeUncalibrated
	goto_if_ge VAR_HOENN_STORY, 11, Seafloor_GaugeStable
	msgbox Seafloor_Text_TestGauge, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Seafloor_GaugeHint
	playse SE_DING_DONG
	msgbox Seafloor_Text_TestResult, MSGBOX_DEFAULT
	goto Seafloor_GaugeEnd

Seafloor_GaugeHint:
	msgbox Seafloor_Text_GaugeHint, MSGBOX_DEFAULT
	goto Seafloor_GaugeEnd

Seafloor_GaugeUncalibrated:
	msgbox Seafloor_Text_Uncalibrated, MSGBOX_DEFAULT
	goto Seafloor_GaugeEnd

Seafloor_GaugeStable:
	msgbox Seafloor_Text_Stable, MSGBOX_DEFAULT
Seafloor_GaugeEnd:
	releaseall
	end

Seafloor_Text_Uncalibrated::
	.string "Gauge offline. Ask the scientist\natop MT. CHIMNEY for readings.$"

Seafloor_Text_TestGauge::
	.string "RED: 8 to 12. BLUE: 8 to 4.\pDoes BLUE relieve pressure?$"

Seafloor_Text_TestResult::
	.string "Correct! The engineer is in\nthe next room to the north.$"

Seafloor_Text_GaugeHint::
	.string "Steam must escape. Look for\nthe reading that goes down.$"

Seafloor_Text_Stable::
	.string "The needle holds steady.\nCool mist drifts from the pipe.$"
