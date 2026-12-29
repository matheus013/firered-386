Johto_SSAqua_CaptainsOffice_MapScripts::
	.byte 0

Johto_SSAqua_CaptainsOffice_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_eq VAR_0x40CB, 3, AquaPulse_Confirm
	goto_if_eq VAR_0x40CB, 4, AquaPulse_Return
	goto_if_eq VAR_0x40CB, 1, AquaPulse_Early
	goto_if_eq VAR_0x40CB, 2, AquaPulse_Early
	msgbox Johto_SSAqua_CaptainsOffice_TalkText, MSGBOX_NPC
	end

Johto_SSAqua_CaptainsOffice_TalkText::
	.string "Welcome aboard the S.S. AQUA!\nVisit the deck on the third floor.$"

AquaPulse_Early:
	msgbox AquaPulse_Proof, MSGBOX_NPC
	end
AquaPulse_Confirm:
	lock
	faceplayer
	msgbox AquaPulse_Question, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AquaPulse_Wrong
	setvar VAR_0x40CB, 4
	msgbox AquaPulse_Port, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Wrong:
	msgbox AquaPulse_Again, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Return:
	msgbox AquaPulse_Port, MSGBOX_NPC
	end

AquaPulse_Proof::
	.string "I need both accounts before\nI can radio the fleet.$"

AquaPulse_Question::
	.string "Was the second flash just\na reflection?$"

AquaPulse_Port::
	.string "One light marks the coast!\nReport to OLIVINE port.$"

AquaPulse_Again::
	.string "Check with the man on 2F.\nWe cannot risk a shipwreck.$"
