Hoenn_Underwater_Route129_MapScripts::
	.byte 0

@ Field notes 101
Echo129::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	setvar VAR_0x40D0, 1
	goto Echo129Read

Echo129Read::
	msgbox Echo129ReadMsg, MSGBOX_DEFAULT
	releaseall
	end

Echo129ReadMsg::
	.string "Rock sings under ROUTE 129.\nThree voices meet on ROUTE 134.$"
