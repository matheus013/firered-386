Johto_SSAqua_1F_Room1_MapScripts::
	.byte 0

AquaCabin_Guide::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_eq VAR_0x40CB, 1, AquaPulse_Sailor
	goto_if_eq VAR_0x40CB, 2, AquaPulse_Replay
	msgbox AquaCabin_Info, MSGBOX_NPC
	end

AquaCabin_Info::
	.string "This is your cabin, {PLAYER}.\nThe CAPTAIN is on 2F.\pThe main exit is north of the\nhall on this floor.$"

AquaPulse_Sailor:
	setvar VAR_0x40CB, 2
AquaPulse_Replay:
	lock
	faceplayer
	msgbox AquaPulse_Log, MSGBOX_DEFAULT
	msgbox AquaPulse_Second, MSGBOX_DEFAULT
	goto AquaPulse_Exit

AquaPulse_Log::
	.string "The tower flashes once.\nA passenger saw TWO flashes!$"
