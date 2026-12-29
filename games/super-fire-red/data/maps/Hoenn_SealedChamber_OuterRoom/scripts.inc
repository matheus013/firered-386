Hoenn_SealedChamber_OuterRoom_MapScripts::
	.byte 0

@ Field notes 101
EchoGuide::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_lt VAR_0x40CD, 1, EchoGuide0
	goto_if_lt VAR_0x40CE, 1, EchoGuide1
	goto_if_lt VAR_0x40D0, 1, EchoGuide2
	goto EchoGuideFinal

EchoGuide0::
	msgbox EchoGuide0Msg, MSGBOX_DEFAULT
	releaseall
	end

EchoGuide0Msg::
	.string "Dive on ROUTE 105. Check the\nfossil at the north wall.$"

EchoGuide1::
	msgbox EchoGuide1Msg, MSGBOX_DEFAULT
	releaseall
	end

EchoGuide1Msg::
	.string "Dive on ROUTE 125. Check the\nfossil at the north wall.$"

EchoGuide2::
	msgbox EchoGuide2Msg, MSGBOX_DEFAULT
	releaseall
	end

EchoGuide2Msg::
	.string "Dive on ROUTE 129. Check the\nfossil at the north wall.$"
EchoGuideFinal::
	msgbox EchoGuideFinalMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoGuideFinalMsg::
	.string "In the next room, touch ROCK,\nthen ICE, then STEEL.$"
