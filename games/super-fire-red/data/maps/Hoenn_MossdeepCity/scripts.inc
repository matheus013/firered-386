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
