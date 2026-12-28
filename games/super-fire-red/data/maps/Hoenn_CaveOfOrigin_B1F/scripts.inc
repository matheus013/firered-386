Hoenn_CaveOfOrigin_B1F_MapScripts::
	.byte 0

HoennStone_GROUDON::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_lt VAR_HOENN_STORY, 15, HoennStone_Quiet
	msgbox HoennStone_Text_GROUDON, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_GROUDON, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_GROUDON, 70
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, HoennStone_GROUDON_Done
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, HoennStone_Retry
	specialvar VAR_RESULT, Nuzlocke_IsActive
	goto_if_eq VAR_RESULT, FALSE, HoennStone_Retry
HoennStone_GROUDON_Done:
	setflag FLAG_0x8F5
	removeobject VAR_LAST_TALKED
	goto HoennStone_End

HoennStone_Text_GROUDON::
	.string "The stone radiates heat.\nAwaken GROUDON?$"

HoennStone_Quiet::
	msgbox HoennStone_Text_Quiet, MSGBOX_DEFAULT
	goto HoennStone_End

HoennStone_Retry::
	msgbox HoennStone_Text_Retry, MSGBOX_DEFAULT
	goto HoennStone_End

HoennStone_Full::
	msgbox HoennStone_Text_Full, MSGBOX_DEFAULT
HoennStone_End::
	release
	end

HoennStone_Text_Quiet::
	.string "The stone is silent. Search\nthe MAGMA and AQUA hideouts.$"

HoennStone_Text_Retry::
	.string "The stone pulses again.$"

HoennStone_Text_Full::
	.string "Make room in your party or PC\nbefore touching the stone.$"
