Hoenn_MeteorFalls_StevensCave_MapScripts::
	.byte 0

AshBell_MeteorFalls_StevensCave_Talk::
@ VAR_0x40E3: 0 idle, 1 ash, 2 bell, 3 report, 4 paid.
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 5, AshBell_MeteorFalls_StevensCave_Hint
	goto_if_eq VAR_0x40E3, 1, AshBell_MeteorFalls_StevensCave_Sand
	goto_if_eq VAR_0x40E3, 2, AshBell_MeteorFalls_StevensCave_Peak
	goto_if_eq VAR_0x40E3, 3, AshBell_MeteorFalls_StevensCave_Pay
	goto_if_ge VAR_0x40E3, 4, AshBell_MeteorFalls_StevensCave_After
	setvar VAR_0x40E3, 1
	goto AshBell_MeteorFalls_StevensCave_Begin
AshBell_MeteorFalls_StevensCave_Pay:
	checkitemspace ITEM_STAR_PIECE, 1
	goto_if_eq VAR_RESULT, FALSE, AshBell_MeteorFalls_StevensCave_Full
	additem ITEM_STAR_PIECE, 1
	goto_if_eq VAR_RESULT, FALSE, AshBell_MeteorFalls_StevensCave_Full
	setvar VAR_0x40E3, 4
	goto AshBell_MeteorFalls_StevensCave_Prize
AshBell_MeteorFalls_StevensCave_After:
	goto_if_lt VAR_HOENN_STORY, 9, AshBell_MeteorFalls_StevensCave_Chart
	goto_if_eq VAR_HOENN_STORY, 9, AshBell_MeteorFalls_StevensCave_Vent
	goto_if_eq VAR_HOENN_STORY, 10, AshBell_MeteorFalls_StevensCave_Valve
	goto AshBell_MeteorFalls_StevensCave_Done

AshBell_MeteorFalls_StevensCave_Hint:
	msgbox AshBell_MeteorFalls_StevensCave_HintLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Begin:
	msgbox AshBell_MeteorFalls_StevensCave_BeginLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Sand:
	msgbox AshBell_MeteorFalls_StevensCave_SandLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Peak:
	msgbox AshBell_MeteorFalls_StevensCave_PeakLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Full:
	msgbox AshBell_MeteorFalls_StevensCave_FullLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Prize:
	msgbox AshBell_MeteorFalls_StevensCave_PrizeLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Done:
	msgbox AshBell_MeteorFalls_StevensCave_DoneLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Chart:
	msgbox AshBell_MeteorFalls_StevensCave_ChartLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Vent:
	msgbox AshBell_MeteorFalls_StevensCave_VentLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_Valve:
	msgbox AshBell_MeteorFalls_StevensCave_ValveLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MeteorFalls_StevensCave_HintLine::
	.string "STEVEN: Have you met the DEVON\nstaff in RUSTBORO yet?\pThey can identify the marks\non this crate.$"

AshBell_MeteorFalls_StevensCave_BeginLine::
	.string "STEVEN: The DEVON seal is real,\nbut this magnet is missing.\pFollow the red ash to 4F of\nMIRAGE TOWER on ROUTE 111.$"

AshBell_MeteorFalls_StevensCave_SandLine::
	.string "Follow the red ash to 4F of\nMIRAGE TOWER on ROUTE 111.$"

AshBell_MeteorFalls_StevensCave_PeakLine::
	.string "Warn the guard on MT. PYRE.\nTake the outdoor path from 1F.$"

AshBell_MeteorFalls_StevensCave_FullLine::
	.string "Your BAG is full. I will keep\nthe STAR PIECE for you.$"

AshBell_MeteorFalls_StevensCave_PrizeLine::
	.string "STEVEN: The false bell lured\nships onto the reef.\pThe channel is safe now!\nYou earned a STAR PIECE.$"

AshBell_MeteorFalls_StevensCave_DoneLine::
	.string "STEVEN: No more false bells.\nThe ships can sail safely.$"

AshBell_MeteorFalls_StevensCave_ChartLine::
	.string "STEVEN: SLATEPORT needs help.\nTry the shipyard by the sea.$"

AshBell_MeteorFalls_StevensCave_VentLine::
	.string "STEVEN: Ask the researcher\non MT. CHIMNEY about the vent.$"

AshBell_MeteorFalls_StevensCave_ValveLine::
	.string "STEVEN: The BLUE valve vents\nsteam in SEAFLOOR CAVERN.$"
