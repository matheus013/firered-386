Johto_TinTower_RoofDay_MapScripts::
	.byte 0

JohtoLegend_HO_OH::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	call JohtoLegend_CheckTrio
	msgbox JohtoLegend_Text_HO_OH, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, JohtoLegend_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, JohtoLegend_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_HO_OH, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_HO_OH, 70
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, JohtoLegend_Retry
	setflag FLAG_0x8F3
	removeobject VAR_LAST_TALKED
	goto JohtoLegend_End

JohtoLegend_Text_HO_OH::
	.string "HO-OH is watching you.\nStart the battle?$"
