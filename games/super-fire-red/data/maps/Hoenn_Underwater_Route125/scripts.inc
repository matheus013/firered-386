Hoenn_Underwater_Route125_MapScripts::
	.byte 0

@ Field notes 101
Echo125::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	setvar VAR_0x40CE, 1
	goto Echo125Read

Echo125Read::
	msgbox Echo125ReadMsg, MSGBOX_DEFAULT
	releaseall
	end

Echo125ReadMsg::
	.string "Steel sings under ROUTE 125.\nThree voices meet on ROUTE 134.$"
