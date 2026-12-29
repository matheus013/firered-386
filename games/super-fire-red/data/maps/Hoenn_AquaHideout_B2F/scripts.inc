Hoenn_AquaHideout_B2F_MapScripts::
	.byte 0

Aqua_Dock::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 14, Aqua_Dock_Wait
	goto_if_gt VAR_HOENN_STORY, 14, Aqua_Dock_Done
	setvar VAR_HOENN_STORY, 15
	playse SE_DING_DONG
	msgbox Aqua_Dock_Text_Advance, MSGBOX_DEFAULT
	release
	end

Aqua_Dock_Wait::
	msgbox Aqua_Dock_Text_Wait, MSGBOX_DEFAULT
	release
	end

Aqua_Dock_Text_Wait::
	.string "The dock is shaking! Check the\nvalve on 4F in the MAGMA base.$"

Aqua_Dock_Text_Advance::
	.string "The sea is calm again!\nTwo signals are still active.\pGROUDON is on B1F of the\nCAVE OF ORIGIN.\pKYOGRE is deep inside\nSEAFLOOR CAVERN.$"

Aqua_Dock_Done::
	goto_if_ne VAR_0x40FD, 0, Backup_CheckDock
	goto_if_lt VAR_0x402D, 3, Backup_CheckDock
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, Backup_CheckDock
	msgbox Backup_Text_Hint, MSGBOX_DEFAULT
Backup_CheckDock:
	goto_if_eq VAR_0x40FD, 2, Backup_Disconnect
	msgbox Aqua_Dock_Text_Done, MSGBOX_DEFAULT
	release
	end

Aqua_Dock_Text_Done::
	.string "Search the CAVE OF ORIGIN\nand SEAFLOOR CAVERN.$"

Backup_Disconnect::
	msgbox Backup_Text_Cable, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Backup_Leave
	giveitem ITEM_MAGNET
	goto_if_eq VAR_RESULT, FALSE, Backup_Full
	setvar VAR_0x40FD, 3
	playse SE_SWITCH
	msgbox Backup_Text_Safe, MSGBOX_DEFAULT
Backup_Leave:
	release
	end

Backup_Full::
	msgbox Backup_Text_Full, MSGBOX_DEFAULT
	goto Backup_Leave

Backup_Text_Cable::
	.string "A MAGNET powers the relay!\nRemove it to stop the signal?$"

Backup_Text_Full::
	.string "Make room for the MAGNET\nand try again.$"

Backup_Text_Hint::
	.string "Radio interference! Talk to\nthe technician on B3F under\lthe shop in MAHOGANY.$"
