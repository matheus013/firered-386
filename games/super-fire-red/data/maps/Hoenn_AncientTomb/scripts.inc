Hoenn_AncientTomb_MapScripts::
	.byte 0

Regi_REGISTEEL::
	goto_if_questlog EventScript_ReleaseEnd
	lock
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
