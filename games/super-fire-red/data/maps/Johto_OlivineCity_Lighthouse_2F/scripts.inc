Johto_OlivineCity_Lighthouse_2F_MapScripts::
	.byte 0

Johto_OlivineCity_Lighthouse_2F_Guide::
	goto_if_lt VAR_OLIVINE_BULLETIN, 1, LightEcho_Hint
	goto_if_gt VAR_OLIVINE_BULLETIN, 2, LightEcho_Hint
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox LightEcho_Text_Code, MSGBOX_DEFAULT
	setvar VAR_OLIVINE_BULLETIN, 2
	goto LightEcho_End

LightEcho_Hint:
	msgbox Johto_OlivineCity_Lighthouse_2F_Text_Hint, MSGBOX_NPC
	end

Johto_OlivineCity_Lighthouse_2F_Text_Hint::
	.string "AMPHAROS can shine a light\nfrom the tip of its tail.$"
