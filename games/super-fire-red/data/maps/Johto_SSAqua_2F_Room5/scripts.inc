Johto_SSAqua_2F_Room5_MapScripts::
	.byte 0

AquaPulse_Witness::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_lt VAR_0x40CB, 2, AquaPulse_Wait
	goto_if_ge VAR_0x40CB, 4, AquaPulse_After
	setvar VAR_0x40CB, 3
	lock
	faceplayer
	msgbox AquaPulse_Mirror, MSGBOX_DEFAULT
	msgbox AquaPulse_Third, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Wait:
	msgbox AquaPulse_Fog, MSGBOX_NPC
	end
AquaPulse_After:
	msgbox AquaPulse_Clear, MSGBOX_NPC
	end

AquaPulse_Mirror::
	.string "The second flash came from\nmy mirror! It is covered now.$"

AquaPulse_Fog::
	.string "I can barely see OLIVINE\nthrough all this fog.$"

AquaPulse_Clear::
	.string "No more mirrors by the window.\nI learned my lesson!$"
