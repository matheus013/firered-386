Hoenn_MirageTower_4F_MapScripts::
	.byte 0

AshBell_MirageTower_4F_Talk::
@ VAR_0x40E3: 0 idle, 1 ash, 2 bell, 3 report, 4 paid.
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x40E3, 0, AshBell_MirageTower_4F_Hint
	goto_if_eq VAR_0x40E3, 2, AshBell_MirageTower_4F_Peak
	goto_if_ge VAR_0x40E3, 3, AshBell_MirageTower_4F_Done
	setvar VAR_0x40E3, 2
	goto AshBell_MirageTower_4F_Scan

AshBell_MirageTower_4F_Hint:
	msgbox AshBell_MirageTower_4F_HintLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MirageTower_4F_Scan:
	msgbox AshBell_MirageTower_4F_ScanLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MirageTower_4F_Peak:
	msgbox AshBell_MirageTower_4F_PeakLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MirageTower_4F_Done:
	msgbox AshBell_MirageTower_4F_DoneLine, MSGBOX_DEFAULT
	goto EventScript_ReleaseEnd

AshBell_MirageTower_4F_HintLine::
	.string "A DEVON crate? Ask STEVEN\nat METEOR FALLS first.$"

AshBell_MirageTower_4F_ScanLine::
	.string "The ash holds iron filings!\nA magnet could ring a bell.\pWarn the guard on MT. PYRE.\nTake the outdoor path from 1F.$"

AshBell_MirageTower_4F_PeakLine::
	.string "Tell the guard at the top of\nMT. PYRE about the magnet.$"

AshBell_MirageTower_4F_DoneLine::
	.string "The magnet is gone. Ships now\nfollow the real bell.$"
