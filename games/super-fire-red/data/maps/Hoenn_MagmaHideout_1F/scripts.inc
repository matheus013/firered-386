Hoenn_MagmaHideout_1F_MapScripts::
	.byte 0

Magma_Log::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 11, Magma_LogWait
	goto_if_ge VAR_HOENN_STORY, 12, Magma_LogDone
	setvar VAR_HOENN_STORY, 12
	playse SE_DING_DONG
	msgbox Magma_Text_LogFound, MSGBOX_DEFAULT
	release
	end

Magma_LogWait::
	msgbox Magma_Text_LogWait, MSGBOX_DEFAULT
	release
	end

Magma_LogDone::
	msgbox Magma_Text_LogDone, MSGBOX_DEFAULT
	release
	end

Magma_Text_LogWait::
	.string "The pressure is too high!\nCheck the SEAFLOOR vent.$"

Magma_Text_LogFound::
	.string "A MAGMA shipment log!\nAQUA took the last crate.\pSurf into the cave northeast\nof LILYCOVE to find it.$"

Magma_Text_LogDone::
	.string "Follow the crate to the cave\nnortheast of LILYCOVE.$"
