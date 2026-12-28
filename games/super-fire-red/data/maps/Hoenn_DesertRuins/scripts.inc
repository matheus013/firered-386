Hoenn_DesertRuins_MapScripts::
	.byte 0

Regi_REGIROCK::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_eq VAR_0x4034, 9, Regi_REGIROCK_Ready
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_eq VAR_0x4034, 0, Regi_REGIROCK_Touch0
	goto_if_eq VAR_0x4034, 1, Regi_REGIROCK_Touch1
	goto Regi_REGIROCK_Reset

Regi_REGIROCK_Ready:
	msgbox Regi_Text_REGIROCK, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_REGIROCK, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_REGIROCK, 70
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, Regi_REGIROCK_Done
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, HoennStone_Retry
	specialvar VAR_RESULT, Nuzlocke_IsActive
	goto_if_eq VAR_RESULT, FALSE, HoennStone_Retry
Regi_REGIROCK_Done:
	setflag FLAG_0x8FC
	removeobject VAR_LAST_TALKED
	goto HoennStone_End

Regi_Text_REGIROCK::
	.string "A seal of sand glows.\nAwaken REGIROCK?$"

@ Seal sequence. Only the last touch releases the seal. 9 persists after fleeing.
Regi_REGIROCK_Touch0:
	goto_if_ne VAR_0x8004, 9, Regi_REGIROCK_Reset
	setvar VAR_0x4034, 1
	goto Regi_PuzzlePulse

Regi_REGIROCK_Touch1:
	goto_if_ne VAR_0x8004, 7, Regi_REGIROCK_Reset
	setvar VAR_0x4034, 9
	goto Regi_PuzzleSolved

Regi_REGIROCK_Reset:
	setvar VAR_0x4034, 0
	msgbox Regi_Text_REGIROCK_Hint, MSGBOX_DEFAULT
	goto HoennStone_End

Regi_Text_REGIROCK_Hint::
	.string "Touch the stone from sunrise,\nthen from sunset.$"

Regi_PuzzlePulse::
	playse SE_BALL
	msgbox Regi_Text_Pulse, MSGBOX_DEFAULT
	goto HoennStone_End

Regi_PuzzleSolved::
	playse SE_DING_DONG
	msgbox Regi_Text_OpenSeal, MSGBOX_DEFAULT
	goto HoennStone_End

Regi_Text_Pulse::
	.string "The stone pulses. Keep going!$"

Regi_Text_OpenSeal::
	.string "The seal broke! Touch the stone\nagain when you're ready.$"
