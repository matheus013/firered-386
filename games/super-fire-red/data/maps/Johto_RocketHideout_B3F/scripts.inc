Johto_RocketHideout_B3F_MapScripts::
	.byte 0

JohtoRelay_Technician::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x402D, 0, JohtoRelay_NeedCode
	goto_if_ge VAR_0x402D, 2, JohtoRelay_Restored
	msgbox JohtoRelay_Text_Prompt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, JohtoRelay_Leave
	setvar VAR_0x402D, 2
	playse SE_SWITCH
JohtoRelay_Restored:
	goto_if_lt VAR_0x402D, 3, Backup_Studio
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, Backup_Studio
	goto_if_lt VAR_HOENN_STORY, 15, Backup_Studio
	goto_if_eq VAR_0x40FD, 3, Backup_Safe
	goto_if_eq VAR_0x40FD, 2, Backup_Dock
	setvar VAR_0x40FD, 1
	msgbox Backup_Text_Echo, MSGBOX_DEFAULT
	release
	end
Backup_Studio:
	msgbox JohtoRelay_Text_Studio, MSGBOX_DEFAULT
JohtoRelay_Leave:
	release
	end

JohtoRelay_NeedCode::
	msgbox JohtoRelay_Text_Panel, MSGBOX_DEFAULT
	release
	end

JohtoRelay_Text_Prompt::
	.string "Cut the TEAM ROCKET signal\nat 91.3 MHz?$"

JohtoRelay_Text_Studio::
	.string "Signal cut! Visit the host on\n5F of the RADIO TOWER.$"

JohtoRelay_Text_Panel::
	.string "I need the frequency from\nthe panel by the B1F entry.$"

Backup_Dock::
	msgbox Backup_Text_Dock, MSGBOX_DEFAULT
	release
	end

Backup_Safe::
	msgbox Backup_Text_Safe, MSGBOX_DEFAULT
	release
	end

Backup_Text_Echo::
	.string "TEAM ROCKET left a backup!\pA signal from HOENN at 91.3 MHz\nis waking the lake again!\pTune the MAGMA receiver on 4F\nto that frequency.$"

Backup_Text_Dock::
	.string "The signal leads to the dock\non B2F of AQUA HIDEOUT!$"

Backup_Text_Safe::
	.string "No more signals! The lake is\nquiet at last.$"
