Johto_MtSilver_Summit_MapScripts::
	.byte 0

@ A local camp choice avoids depending on an RTC on FireRed.
Silver_Camp::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_TEMP_E, 1, Silver_Dawn
	msgbox Silver_Text_Dusk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Silver_End
	closemessage
	fadescreen FADE_TO_BLACK
	setweather 11
	setvar VAR_TEMP_E, 1
	goto Silver_Wake

Silver_Dawn::
	msgbox Silver_Text_Dawn, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Silver_End
	closemessage
	fadescreen FADE_TO_BLACK
	setweather 4
	setvar VAR_TEMP_E, 0
Silver_Wake:
	doweather
	fadescreen FADE_FROM_BLACK
Silver_End:
	release
	end

Silver_Text_Dusk::
	.string "Camp here until nightfall?$"

Silver_Text_Dawn::
	.string "Rest here until sunrise?$"
