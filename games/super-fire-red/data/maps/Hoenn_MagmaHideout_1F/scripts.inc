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
	goto Magma_LogEmblem

Magma_LogWait::
	msgbox Magma_Text_LogWait, MSGBOX_DEFAULT
	release
	end

Magma_LogDone::
	goto_if_gt VAR_HOENN_STORY, 13, Magma_LogReturned
	goto_if_eq VAR_HOENN_STORY, 13, Magma_LogValve
	msgbox Magma_Text_LogDone, MSGBOX_DEFAULT
Magma_LogEmblem:
	@ The log advances the story even if the Key Items pocket is full.
	checkitem ITEM_MAGMA_EMBLEM
	goto_if_eq VAR_RESULT, TRUE, Magma_LogEnd
	checkpcitem ITEM_MAGMA_EMBLEM
	goto_if_eq VAR_RESULT, TRUE, Magma_LogEnd
	giveitem ITEM_MAGMA_EMBLEM
	call_if_eq VAR_RESULT, FALSE, EventScript_BagIsFullRet
Magma_LogEnd:
	release
	end

Magma_Text_LogWait::
	.string "The pressure is too high!\nCheck the SEAFLOOR vent.$"

Magma_Text_LogFound::
	.string "A MAGMA shipment log!\nAQUA took the last crate.\pSurf into the cave northeast\nof LILYCOVE to find it.$"

Magma_Text_LogDone::
	.string "Follow the crate to the cave\nnortheast of LILYCOVE.$"

Magma_LogReturned::
	msgbox Magma_Text_Returned, MSGBOX_DEFAULT
	goto Magma_LogEmblem

Magma_LogValve::
	msgbox Magma_Text_Valve, MSGBOX_DEFAULT
	goto Magma_LogEmblem

Magma_Text_Valve::
	.string "STERN has the charts.\nCheck the valve on 4F.$"
Magma_Text_Returned::
	.string "Charts returned to STERN.\nValve inspection complete.$"
