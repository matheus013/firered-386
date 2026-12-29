Johto_MtSilver_Snow_MapScripts::
	.byte 0

@ Field notes 101
SilverBell::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_eq VAR_0x40D3, 2, SilverBellAfter
	setvar VAR_0x40D3, 1
	goto SilverBellBefore
SilverBellBefore::
	msgbox SilverBellBeforeMsg, MSGBOX_DEFAULT
	releaseall
	end

SilverBellBeforeMsg::
	.string "The wind ate my call. Could you\ntell the MART team on 6F?$"
SilverBellAfter::
	msgbox SilverBellAfterMsg, MSGBOX_DEFAULT
	releaseall
	end

SilverBellAfterMsg::
	.string "My brother heard my bell.\nThanks for carrying the news!$"
