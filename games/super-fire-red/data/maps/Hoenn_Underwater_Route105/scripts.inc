Hoenn_Underwater_Route105_MapScripts::
	.byte 0

@ Field notes 101
Echo105::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	setvar VAR_0x40CD, 1
	goto Echo105Read

Echo105Read::
	msgbox Echo105ReadMsg, MSGBOX_DEFAULT
	releaseall
	end

Echo105ReadMsg::
	.string "Ice sings under ROUTE 105.\nThree voices meet on ROUTE 134.$"
