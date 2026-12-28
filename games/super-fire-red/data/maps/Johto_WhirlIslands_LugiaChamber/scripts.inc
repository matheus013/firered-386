Johto_WhirlIslands_LugiaChamber_MapScripts::
	.byte 0

JohtoLegend_LUGIA::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	call JohtoLegend_CheckTrio
	msgbox JohtoLegend_Text_LUGIA, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, JohtoLegend_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, JohtoLegend_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_LUGIA, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_LUGIA, 70
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, JohtoLegend_Retry
	setflag FLAG_0x8F4
	removeobject VAR_LAST_TALKED
	goto JohtoLegend_End

JohtoLegend_Text_LUGIA::
	.string "LUGIA is watching you.\nStart the battle?$"
