Hoenn_IslandCave_MapScripts::
	.byte 0

Regi_REGICE::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_eq VAR_0x403F, 9, Regi_REGICE_Ready
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_eq VAR_0x403F, 0, Regi_REGICE_Touch0
	goto_if_eq VAR_0x403F, 1, Regi_REGICE_Touch1
	goto_if_eq VAR_0x403F, 2, Regi_REGICE_Touch2
	goto_if_eq VAR_0x403F, 3, Regi_REGICE_Touch3
	goto Regi_REGICE_Reset

Regi_REGICE_Ready:
	msgbox Regi_Text_REGICE, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_REGICE, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_REGICE, 70
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, Regi_REGICE_Done
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, HoennStone_Retry
	specialvar VAR_RESULT, Nuzlocke_IsActive
	goto_if_eq VAR_RESULT, FALSE, HoennStone_Retry
Regi_REGICE_Done:
	setflag FLAG_0x8FD
	removeobject VAR_LAST_TALKED
	goto HoennStone_End

Regi_Text_REGICE::
	.string "A seal of ice glows.\nAwaken REGICE?$"

@ Seal sequence. Only the last touch releases the seal. 9 persists after fleeing.
Regi_REGICE_Touch0:
	goto_if_ne VAR_0x8005, 6, Regi_REGICE_Reset
	setvar VAR_0x403F, 1
	goto Regi_PuzzlePulse

Regi_REGICE_Touch1:
	goto_if_ne VAR_0x8004, 9, Regi_REGICE_Reset
	setvar VAR_0x403F, 2
	goto Regi_PuzzlePulse

Regi_REGICE_Touch2:
	goto_if_ne VAR_0x8005, 8, Regi_REGICE_Reset
	setvar VAR_0x403F, 3
	goto Regi_PuzzlePulse

Regi_REGICE_Touch3:
	goto_if_ne VAR_0x8004, 7, Regi_REGICE_Reset
	setvar VAR_0x403F, 9
	goto Regi_PuzzleSolved

Regi_REGICE_Reset:
	setvar VAR_0x403F, 0
	msgbox Regi_Text_REGICE_Hint, MSGBOX_DEFAULT
	goto HoennStone_End

Regi_Text_REGICE_Hint::
	.string "Start north. Touch each side\nclockwise, once per side.$"
