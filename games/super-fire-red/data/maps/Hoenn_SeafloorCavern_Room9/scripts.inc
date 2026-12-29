Hoenn_SeafloorCavern_Room9_MapScripts::
	.byte 0

Seafloor_Engineer::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 10, Seafloor_Wait
	goto_if_ge VAR_HOENN_STORY, 11, Seafloor_Clear
	msgbox Seafloor_Text_Valve, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Seafloor_Retry
	additem ITEM_SHELL_BELL, 1
	goto_if_eq VAR_RESULT, FALSE, Seafloor_Full
	setvar VAR_HOENN_STORY, 11
	playse SE_DING_DONG
	msgbox Seafloor_Text_Success, MSGBOX_DEFAULT
	release
	end

Seafloor_Wait::
	msgbox Seafloor_Text_Wait, MSGBOX_DEFAULT
	release
	end

Seafloor_Retry::
	msgbox Seafloor_Text_Retry, MSGBOX_DEFAULT
	release
	end

Seafloor_Full::
	msgbox Seafloor_Text_Full, MSGBOX_DEFAULT
	release
	end

Seafloor_Clear::
	goto_if_eq VAR_HOENN_STORY, 11, Seafloor_FollowTracks
	msgbox Seafloor_Text_Clear, MSGBOX_DEFAULT
	release
	end

Seafloor_FollowTracks::
	msgbox Seafloor_Text_FollowTracks, MSGBOX_DEFAULT
	release
	end

Seafloor_Text_FollowTracks::
	.string "The vent is clear! Follow the\ntracks on JAGGED PASS.\pCheck the shipping log inside\nthe MAGMA hideout.$"

Seafloor_Text_Valve::
	.string "Two valves, RED and BLUE.\nShould I open the RED one?$"

Seafloor_Text_Wait::
	.string "Get the pressure readings from\nthe summit of MT. CHIMNEY.$"

Seafloor_Text_Retry::
	.string "That one feeds the furnace!\nCheck the summit readings.$"

Seafloor_Text_Success::
	.string "BLUE worked! The vent is clear.\nTake this SHELL BELL!$"

Seafloor_Text_Full::
	.string "Make room in your BAG for a\nSHELL BELL and try again.$"

Seafloor_Text_Clear::
	.string "The vent is clear. MT. CHIMNEY\nis safe again!$"

HoennStone_KYOGRE::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_lt VAR_HOENN_STORY, 15, HoennStone_Quiet
	msgbox HoennStone_Text_KYOGRE, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_KYOGRE, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_KYOGRE, 70
	special StartLegendaryBattle
	waitstate
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, HoennStone_KYOGRE_Done
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, HoennStone_Retry
	specialvar VAR_RESULT, Nuzlocke_IsActive
	goto_if_eq VAR_RESULT, FALSE, HoennStone_Retry
HoennStone_KYOGRE_Done:
	setflag FLAG_0x8F6
	removeobject VAR_LAST_TALKED
	goto HoennStone_End

HoennStone_Text_KYOGRE::
	.string "The stone hums like the tide.\nAwaken KYOGRE?$"
