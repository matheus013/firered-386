Johto_OlivineCity_PortInside_MapScripts::
	.byte 0

Johto_OlivineCity_PortInside_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	goto_if_ge VAR_0x40CB, 1, AquaPulse_Progress
	goto_if_ne VAR_0x40F8, 3, AquaPulse_Beacon
	lock
	faceplayer
	msgbox AquaPulse_Request, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AquaPulse_Tour
	setvar VAR_0x40CB, 1
	msgbox AquaPulse_First, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Tour:
	msgbox Johto_OlivineCity_PortInside_TalkText, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Beacon:
	msgbox Johto_OlivineCity_PortInside_TalkText, MSGBOX_NPC
	end

Johto_OlivineCity_PortInside_TalkText::
	.string "S.S. AQUA is open for tours.\nLILYCOVE ferry on the beach.$"

@ 0 = not started, 1 = search, 2 = sailor heard, 3 = witness found,
@ 4 = captain confirmed, 5 = reward delivered.
AquaPulse_Progress:
	lock
	faceplayer
	goto_if_eq VAR_0x40CB, 1, AquaPulse_Guide1
	goto_if_eq VAR_0x40CB, 2, AquaPulse_Guide2
	goto_if_eq VAR_0x40CB, 3, AquaPulse_Guide3
	goto_if_eq VAR_0x40CB, 4, AquaPulse_Pay
	msgbox AquaPulse_Epilogue, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Guide1:
	msgbox AquaPulse_First, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Guide2:
	msgbox AquaPulse_Second, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Guide3:
	msgbox AquaPulse_Third, MSGBOX_DEFAULT
	goto AquaPulse_Exit
AquaPulse_Pay:
	checkitemspace ITEM_BIG_PEARL, 1
	goto_if_eq VAR_RESULT, FALSE, AquaPulse_Full
	msgbox AquaPulse_Thanks, MSGBOX_DEFAULT
	giveitem ITEM_BIG_PEARL, 1
	setvar VAR_0x40CB, 5
	goto AquaPulse_Exit
AquaPulse_Full:
	msgbox AquaPulse_Bag, MSGBOX_DEFAULT
AquaPulse_Exit:
	release
	end

AquaPulse_Request::
	.string "AMPHAROS is well, yet we see\na second light. Investigate?$"

AquaPulse_First::
	.string "Ask the sailor in your cabin.\nFirst door from the left, 1F.$"

AquaPulse_Second::
	.string "Find the passenger on 2F.\nSecond door from the right.$"

AquaPulse_Third::
	.string "Tell the CAPTAIN on 2F.\nTake the stairs on the right.$"

AquaPulse_Thanks::
	.string "The fog has lifted! Two boats\nare back. This pearl is yours.$"

AquaPulse_Bag::
	.string "Make room for a BIG PEARL.\nI will keep it safe for you.$"

AquaPulse_Epilogue::
	.string "The crew waves at AMPHAROS\nnow. No more false lights!$"

AquaBoard_Hint::
	goto_if_eq VAR_0x40CB, 1, AquaBoard_1
	goto_if_eq VAR_0x40CB, 2, AquaBoard_2
	goto_if_eq VAR_0x40CB, 3, AquaBoard_3
	goto_if_eq VAR_0x40CB, 4, AquaBoard_4
	goto_if_ge VAR_0x40CB, 5, AquaBoard_5
	msgbox AquaBoard_Start, MSGBOX_DEFAULT
	goto AquaBoard_End
AquaBoard_1:
	msgbox AquaPulse_First, MSGBOX_DEFAULT
	goto AquaBoard_End
AquaBoard_2:
	msgbox AquaPulse_Second, MSGBOX_DEFAULT
	goto AquaBoard_End
AquaBoard_3:
	msgbox AquaPulse_Third, MSGBOX_DEFAULT
	goto AquaBoard_End
AquaBoard_4:
	msgbox AquaPulse_Port, MSGBOX_DEFAULT
	goto AquaBoard_End
AquaBoard_5:
	msgbox AquaBoard_Safe, MSGBOX_DEFAULT
AquaBoard_End:
	releaseall
	end

AquaBoard_Start::
	.string "Ask at the port office about\nthe OLIVINE lighthouse.$"

AquaBoard_Safe::
	.string "Through the glass, you see\none light. Both boats are home.$"
