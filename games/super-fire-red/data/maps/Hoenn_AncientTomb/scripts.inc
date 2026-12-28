Hoenn_AncientTomb_MapScripts::
	.byte 0

Regi_REGISTEEL::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_eq VAR_0x4041, 9, Regi_REGISTEEL_Ready
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_eq VAR_0x4041, 0, Regi_REGISTEEL_Touch0
	goto_if_eq VAR_0x4041, 1, Regi_REGISTEEL_Touch1
	goto_if_eq VAR_0x4041, 2, Regi_REGISTEEL_Touch2
	goto Regi_REGISTEEL_Reset

Regi_REGISTEEL_Ready:
	msgbox Regi_Text_REGISTEEL, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_REGISTEEL, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_REGISTEEL, 70
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, Regi_REGISTEEL_Done
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, HoennStone_Retry
	specialvar VAR_RESULT, Nuzlocke_IsActive
	goto_if_eq VAR_RESULT, FALSE, HoennStone_Retry
Regi_REGISTEEL_Done:
	setflag FLAG_0x8FE
	removeobject VAR_LAST_TALKED
	goto HoennStone_End

Regi_Text_REGISTEEL::
	.string "A seal of steel glows.\nAwaken REGISTEEL?$"

@ Seal sequence. Only the last touch releases the seal. 9 persists after fleeing.
Regi_REGISTEEL_Touch0:
	goto_if_ne VAR_0x8005, 8, Regi_REGISTEEL_Reset
	setvar VAR_0x4041, 1
	goto Regi_PuzzlePulse

Regi_REGISTEEL_Touch1:
	goto_if_ne VAR_0x8005, 8, Regi_REGISTEEL_Reset
	setvar VAR_0x4041, 2
	goto Regi_PuzzlePulse

Regi_REGISTEEL_Touch2:
	goto_if_ne VAR_0x8005, 6, Regi_REGISTEEL_Reset
	setvar VAR_0x4041, 9
	goto Regi_PuzzleSolved

Regi_REGISTEEL_Reset:
	setvar VAR_0x4041, 0
	msgbox Regi_Text_REGISTEEL_Hint, MSGBOX_DEFAULT
	goto HoennStone_End

Regi_Text_REGISTEEL_Hint::
	.string "Strike the south face twice,\nthen the opposite face once.$"
