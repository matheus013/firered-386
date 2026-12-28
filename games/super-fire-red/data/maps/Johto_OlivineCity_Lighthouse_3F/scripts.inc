Johto_OlivineCity_Lighthouse_3F_MapScripts::
	.byte 0

Johto_OlivineCity_Lighthouse_3F_Quiz::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Johto_OlivineCity_Lighthouse_3F_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Johto_OlivineCity_Lighthouse_3F_Correct
	msgbox Johto_OlivineCity_Lighthouse_3F_Text_TryAgain, MSGBOX_DEFAULT
	release
	end

Johto_OlivineCity_Lighthouse_3F_Correct::
	msgbox Johto_OlivineCity_Lighthouse_3F_Text_Correct, MSGBOX_DEFAULT
	release
	end

Johto_OlivineCity_Lighthouse_3F_Text_Question::
	.string "Does AMPHAROS guide ships\nwith the light on its tail?$"

Johto_OlivineCity_Lighthouse_3F_Text_TryAgain::
	.string "Look at the tip of its tail.\nIt shines across the sea.$"

Johto_OlivineCity_Lighthouse_3F_Text_Correct::
	.string "Right! Sailors out at sea\ncan see that light for miles.$"
