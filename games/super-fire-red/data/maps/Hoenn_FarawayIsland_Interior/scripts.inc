Hoenn_FarawayIsland_Interior_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Faraway_Load
	.byte 0

Faraway_Load::
	clearflag FLAG_TEMP_1
	goto_if_ne VAR_0x406D, 2, Faraway_LoadEnd
	setflag FLAG_TEMP_1
Faraway_LoadEnd:
	end

Faraway_Mew::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_0x406D, 1, Faraway_Stay
	msgbox Faraway_Text_Mew, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Faraway_Stay
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_MEW, CRY_MODE_ENCOUNTER
	waitmoncry
	seteventmon SPECIES_MEW, 70
	setflag FLAG_SYS_SPECIAL_WILD_BATTLE
	special StartLegendaryBattle
	waitstate
	clearflag FLAG_SYS_SPECIAL_WILD_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Faraway_Retry
	setvar VAR_0x406D, 2
	setflag FLAG_TEMP_1
	removeobject 1
	goto Faraway_Stay

Faraway_Retry::
	msgbox Faraway_Text_Retry, MSGBOX_DEFAULT
	goto Faraway_Stay

Faraway_Text_Mew::
	.string "MEW giggles in the grass.\nPlay with MEW?$"

Faraway_Text_Retry::
	.string "MEW wants to play again!$"
