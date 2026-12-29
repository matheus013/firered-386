Johto_OlivineCity_Lighthouse_1F_MapScripts::
	.byte 0

Johto_OlivineCity_Lighthouse_1F_Guide::
	goto_if_ne VAR_SLATEPORT_BULLETIN, 6, LightEcho_Default
	goto_if_ne VAR_0x40F8, 3, LightEcho_Default
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_OLIVINE_BULLETIN, 4, LightEcho_Report
	goto_if_ge VAR_OLIVINE_BULLETIN, 2, LightEcho_Upstairs
	goto_if_eq VAR_OLIVINE_BULLETIN, 1, LightEcho_Listen
	msgbox LightEcho_Text_Offer, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, LightEcho_End
	setvar VAR_OLIVINE_BULLETIN, 1
LightEcho_Listen:
	msgbox LightEcho_Text_Listen, MSGBOX_DEFAULT
	goto LightEcho_End
LightEcho_Upstairs:
	msgbox LightEcho_Text_Upstairs, MSGBOX_DEFAULT
	goto LightEcho_End
LightEcho_Report:
	msgbox LightEcho_Text_Report, MSGBOX_DEFAULT
LightEcho_End::
	release
	end

LightEcho_Default:
	msgbox Johto_OlivineCity_Lighthouse_1F_Text_Hint, MSGBOX_NPC
	end

Johto_OlivineCity_Lighthouse_1F_Text_Hint::
	.string "OLIVINE LIGHTHOUSE is open.\nMeet the keeper on the top floor.$"
