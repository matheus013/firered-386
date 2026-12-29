Johto_MtSilver_MountainSide_MapScripts::
	.byte 0

@ Field notes 101
SilverTrail::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_eq VAR_0x40D3, 2, SilverTrailAfter
	goto SilverTrailBefore
SilverTrailBefore::
	msgbox SilverTrailBeforeMsg, MSGBOX_DEFAULT
	releaseall
	end

SilverTrailBeforeMsg::
	.string "I marked this trail with bells.\nMy sister took one up the snow.$"
SilverTrailAfter::
	msgbox SilverTrailAfterMsg, MSGBOX_DEFAULT
	releaseall
	end

SilverTrailAfterMsg::
	.string "Her bell was on the radio!\nNow I know she made it.$"
