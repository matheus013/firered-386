Hoenn_SealedChamber_InnerRoom_MapScripts::
	.byte 0

@ Field notes 101
EchoRock::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_eq VAR_0x40D1, 3, EchoQuiet
	goto_if_eq VAR_0x40CD, 0, EchoMissing
	goto_if_eq VAR_0x40CE, 0, EchoMissing
	goto_if_eq VAR_0x40D0, 0, EchoMissing
	goto_if_ne VAR_0x40D1, 0, EchoReset
	setvar VAR_0x40D1, 1
	goto EchoRockHit

EchoRockHit::
	msgbox EchoRockHitMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoRockHitMsg::
	.string "Rock answers. A low hum remains.$"
EchoIce::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_eq VAR_0x40D1, 3, EchoQuiet
	goto_if_eq VAR_0x40CD, 0, EchoMissing
	goto_if_eq VAR_0x40CE, 0, EchoMissing
	goto_if_eq VAR_0x40D0, 0, EchoMissing
	goto_if_ne VAR_0x40D1, 1, EchoReset
	setvar VAR_0x40D1, 2
	goto EchoIceHit

EchoIceHit::
	msgbox EchoIceHitMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoIceHitMsg::
	.string "Ice answers. A low hum remains.$"
EchoSteel::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_eq VAR_0x40D1, 3, EchoQuiet
	goto_if_eq VAR_0x40CD, 0, EchoMissing
	goto_if_eq VAR_0x40CE, 0, EchoMissing
	goto_if_eq VAR_0x40D0, 0, EchoMissing
	goto_if_ne VAR_0x40D1, 2, EchoReset
	additem ITEM_PP_MAX
	goto_if_eq VAR_RESULT, FALSE, EchoFull
	setvar VAR_0x40D1, 3
	goto EchoSteelHit

EchoSteelHit::
	msgbox EchoSteelHitMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoSteelHitMsg::
	.string "Steel answers. A PP MAX falls!\nReport at GOLDENROD MART 6F.$"
EchoReset:
	setvar VAR_0x40D1, 0
	goto EchoRetry

EchoRetry::
	msgbox EchoRetryMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoRetryMsg::
	.string "Silence. Try ROCK on the right,\nICE on the left, STEEL between.$"
EchoMissing::
	msgbox EchoMissingMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoMissingMsg::
	.string "The stones need three voices.\nAsk outside this room.$"
EchoFull::
	msgbox EchoFullMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoFullMsg::
	.string "Make space for a PP MAX.\nTouch STEEL again.$"
EchoQuiet::
	msgbox EchoQuietMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoQuietMsg::
	.string "The stones are quiet. Tell the\nreporter in GOLDENROD MART, 6F.$"
