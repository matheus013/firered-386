Hoenn_SkyPillar_Top_MapScripts::
	.byte 0

Hoenn_SkyPillar_Top_Guide::
	lock
	faceplayer
	goto_if_eq VAR_SKY_PILLAR_LOG, 1, Hoenn_SkyPillar_Top_Return
	setvar VAR_SKY_PILLAR_LOG, 1
	msgbox Hoenn_SkyPillar_Top_Text_First, MSGBOX_DEFAULT
	release
	end

Hoenn_SkyPillar_Top_Return::
	msgbox Hoenn_SkyPillar_Top_Text_Return, MSGBOX_DEFAULT
	release
	end

Hoenn_SkyPillar_Top_Text_First::
	.string "{PLAYER} signed the summit log!\n"
	.string "SKY PILLAR, above ROUTE 131.$"

Hoenn_SkyPillar_Top_Text_Return::
	.string "Your name is still here, {PLAYER}!\n"
	.string "You can see PACIFIDLOG to the west.$"

SkyStone_RAYQUAZA::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_unset FLAG_0x8F5, SkyStone_Sleep
	goto_if_unset FLAG_0x8F6, SkyStone_Sleep
	msgbox SkyStone_Text_RAYQUAZA, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_RAYQUAZA, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_RAYQUAZA, 70
	special StartLegendaryBattle
	waitstate
	call SkyStone_Check
	setflag FLAG_0x8F9
	removeobject VAR_LAST_TALKED
	msgbox SkyStone_Text_Pair, MSGBOX_DEFAULT
	goto HoennStone_End

SkyStone_Text_RAYQUAZA::
	.string "The sky shakes!\nCall RAYQUAZA?$"

SkyStone_Check::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, SkyStone_Resolved
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, HoennStone_Retry
	specialvar VAR_RESULT, Nuzlocke_IsActive
	goto_if_eq VAR_RESULT, FALSE, HoennStone_Retry
SkyStone_Resolved:
	return

SkyStone_Sleep::
	msgbox SkyStone_Text_Sleep, MSGBOX_DEFAULT
	goto HoennStone_End

SkyStone_Wait::
	msgbox SkyStone_Text_Wait, MSGBOX_DEFAULT
	goto HoennStone_End

SkyStone_Text_Sleep::
	.string "The stone is cold. Face\nGROUDON and KYOGRE first.$"

SkyStone_Text_Wait::
	.string "A shadow circles the tower.\nVisit the top of SKY PILLAR.$"

SkyStone_Text_Pair::
	.string "Two lights cross the sky!\p"
	.string "One heads to the SPACE CENTER\nin MOSSDEEP. The other flies\lto PACIFIDLOG's POKEMON CENTER.$"
