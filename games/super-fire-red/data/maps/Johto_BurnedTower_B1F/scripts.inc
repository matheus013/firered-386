Johto_BurnedTower_B1F_MapScripts::
	.byte 0

JohtoLegend_RAIKOU::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	msgbox JohtoLegend_Text_RAIKOU, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, JohtoLegend_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, JohtoLegend_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_RAIKOU, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_RAIKOU, 65
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	call JohtoLegend_CheckResult
	setflag FLAG_0x8F0
	removeobject VAR_LAST_TALKED
	goto JohtoLegend_TrioCaught

JohtoLegend_Text_RAIKOU::
	.string "RAIKOU is watching you.\nStart the battle?$"

JohtoLegend_ENTEI::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	msgbox JohtoLegend_Text_ENTEI, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, JohtoLegend_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, JohtoLegend_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_ENTEI, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_ENTEI, 65
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	call JohtoLegend_CheckResult
	setflag FLAG_0x8F1
	removeobject VAR_LAST_TALKED
	goto JohtoLegend_TrioCaught

JohtoLegend_Text_ENTEI::
	.string "ENTEI is watching you.\nStart the battle?$"

JohtoLegend_SUICUNE::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	msgbox JohtoLegend_Text_SUICUNE, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, JohtoLegend_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, JohtoLegend_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_SUICUNE, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_SUICUNE, 65
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	call JohtoLegend_CheckResult
	setflag FLAG_0x8F2
	removeobject VAR_LAST_TALKED
	goto JohtoLegend_TrioCaught

JohtoLegend_Text_SUICUNE::
	.string "SUICUNE is watching you.\nStart the battle?$"

@ One Hardcore encounter per area means the three beasts cannot all be caught.
JohtoLegend_CheckResult::
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, JohtoLegend_Resolved
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, JohtoLegend_Retry
	specialvar VAR_RESULT, Nuzlocke_IsActive
	goto_if_eq VAR_RESULT, FALSE, JohtoLegend_Retry
JohtoLegend_Resolved:
	return

JohtoLegend_TrioCaught::
	goto_if_unset FLAG_0x8F0, JohtoLegend_End
	goto_if_unset FLAG_0x8F1, JohtoLegend_End
	goto_if_unset FLAG_0x8F2, JohtoLegend_End
	msgbox JohtoLegend_Text_Summons, MSGBOX_DEFAULT
	goto JohtoLegend_End

JohtoLegend_CheckTrio::
	goto_if_unset FLAG_0x8F0, JohtoLegend_Wait
	goto_if_unset FLAG_0x8F1, JohtoLegend_Wait
	goto_if_unset FLAG_0x8F2, JohtoLegend_Wait
	return

JohtoLegend_Wait::
	msgbox JohtoLegend_Text_Wait, MSGBOX_DEFAULT
	goto JohtoLegend_End

JohtoLegend_Retry::
	msgbox JohtoLegend_Text_Retry, MSGBOX_DEFAULT
	goto JohtoLegend_End

JohtoLegend_Full::
	msgbox JohtoLegend_Text_Full, MSGBOX_DEFAULT

JohtoLegend_End::
	release
	end

JohtoLegend_Text_Summons::
	.string "Bells ring on BELL TOWER's roof.\nA cry echoes in WHIRL ISLANDS!$"

JohtoLegend_Text_Wait::
	.string "It waits for the three beasts.\nMeet them below BURNED TOWER.$"

JohtoLegend_Text_Retry::
	.string "It waits for another challenge.$"

JohtoLegend_Text_Full::
	.string "Make room in your party or PC\nbefore challenging it.$"
