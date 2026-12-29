Hoenn_Underwater_Route134_MapScripts::
	.byte 0

@ Field notes 101
EchoMouth::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_eq VAR_0x40D1, 3, EchoMouthAfter
	goto EchoMouthBefore
EchoMouthBefore::
	msgbox EchoMouthBeforeMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoMouthBeforeMsg::
	.string "A carving points west.\nA door hides in the rock.$"
EchoMouthAfter::
	msgbox EchoMouthAfterMsg, MSGBOX_DEFAULT
	releaseall
	end

EchoMouthAfterMsg::
	.string "A tide mark circles the door.\nAll three voices are still.$"
