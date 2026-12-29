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
	goto_if_eq VAR_0x40FD, 1, Backup_Tune
	goto_if_eq VAR_0x40FD, 2, Backup_Dock
	msgbox Magma_Valve_Text_Done, MSGBOX_DEFAULT
	release
	end

Magma_Valve_Text_Done::
	.string "The pressure is stable again.$"

Backup_Tune::
	msgbox Backup_Text_Tune, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Backup_Retry
	setvar VAR_0x40FD, 2
	playse SE_SWITCH
	goto Backup_Dock

Backup_Retry::
	msgbox Backup_Text_Retry, MSGBOX_DEFAULT
	release
	end

Backup_Text_Tune::
	.string "Tune the receiver to 91.3 MHz\ninstead of 93.1 MHz?$"

Backup_Text_Retry::
	.string "Only static on 93.1 MHz.\nTry the other frequency.$"
