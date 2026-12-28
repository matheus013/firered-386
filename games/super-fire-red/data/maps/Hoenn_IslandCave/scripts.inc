Hoenn_IslandCave_MapScripts::
	.byte 0

Regi_REGICE::
	goto_if_questlog EventScript_ReleaseEnd
	lock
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
