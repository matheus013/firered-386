Hoenn_MossdeepCity_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Hoenn_MossdeepCity_OnTransition
	.byte 0

Hoenn_MossdeepCity_OnTransition:
	setworldmapflag FLAG_WORLD_MAP_MOSSDEEP_CITY
	end

SkyStone_LATIOS::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_unset FLAG_0x8F9, SkyStone_Wait
	setvar VAR_0x8004, SPECIES_LATIOS
	call Mossdeep_Preview
	msgbox SkyStone_Text_LATIOS, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_LATIOS, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_LATIOS, 70
	special StartLegendaryBattle
	waitstate
	call SkyStone_Check
	setflag FLAG_0x8FA
	removeobject VAR_LAST_TALKED
	goto HoennStone_End

SkyStone_Text_LATIOS::
	.string "A blue light flashes!\nCall LATIOS?$"

Mossdeep_Preview::
	specialvar VAR_RESULT, Nuzlocke_PreviewEncounter
	goto_if_eq VAR_RESULT, 0, Mossdeep_PreviewEnd
	goto_if_eq VAR_RESULT, 2, Mossdeep_Spent
	goto_if_eq VAR_RESULT, 3, Mossdeep_Duplicate
	msgbox Mossdeep_Text_Warning, MSGBOX_DEFAULT
Mossdeep_PreviewEnd:
	return

Mossdeep_Spent:
	msgbox Mossdeep_Text_Spent, MSGBOX_DEFAULT
	return

Mossdeep_Duplicate:
	msgbox Mossdeep_Text_Duplicate, MSGBOX_DEFAULT
	return

Mossdeep_Text_Warning::
	.string "HARDCORE: LATIOS and JIRACHI\nshare one MOSSDEEP catch.\pStarting this battle uses it,\neven if you flee. Say NO to wait.$"

Mossdeep_Text_Spent::
	.string "LATIOS and JIRACHI share one\nMOSSDEEP catch. You used it.\pYou can battle, but you cannot\ncatch either one.$"

Mossdeep_Text_Duplicate::
	.string "You already caught this species.\nYou can only battle it.\pThis keeps the shared try for\nLATIOS and JIRACHI intact.$"
