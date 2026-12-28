Hoenn_MagmaHideout_4F_MapScripts::
	.byte 0

Magma_Valve::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 13, Magma_Valve_Wait
	goto_if_gt VAR_HOENN_STORY, 13, Magma_Valve_Done
	setvar VAR_HOENN_STORY, 14
	playse SE_DING_DONG
	msgbox Magma_Valve_Text_Advance, MSGBOX_DEFAULT
	release
	end

Magma_Valve_Wait::
	msgbox Magma_Valve_Text_Wait, MSGBOX_DEFAULT
	release
	end

Magma_Valve_Text_Wait::
	.string "The gauge is jammed.\nFind the missing charts first.$"

Magma_Valve_Text_Advance::
	.string "The charts show a fault line!\nI can vent the pressure now.\pWarn the sailor at the dock\non B2F of the AQUA HIDEOUT.$"

Magma_Valve_Done::
	msgbox Magma_Valve_Text_Done, MSGBOX_DEFAULT
	release
	end

Magma_Valve_Text_Done::
	.string "The pressure is stable again.$"
