Hoenn_AquaHideout_1F_MapScripts::
	.byte 0

Aqua_Log::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 12, Aqua_LogWait
	goto_if_ge VAR_HOENN_STORY, 13, Aqua_LogDone
	setvar VAR_HOENN_STORY, 13
	playse SE_DING_DONG
	msgbox Aqua_Text_LogFound, MSGBOX_DEFAULT
	release
	end

Aqua_LogWait::
	msgbox Aqua_Text_LogWait, MSGBOX_DEFAULT
	release
	end

Aqua_LogDone::
	msgbox Aqua_Text_LogDone, MSGBOX_DEFAULT
	release
	end

Aqua_Text_LogWait::
	.string "I need the shipment log from\nMAGMA on JAGGED PASS.$"

Aqua_Text_LogFound::
	.string "The log matches this crate!\nThese are the stolen charts.\pI will return them to STERN.\nThe shipping lanes are safe!$"

Aqua_Text_LogDone::
	.string "STERN has the charts again.\nThanks for your help!$"
