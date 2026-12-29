Hoenn_EverGrandeCity_PokemonLeague_1F_MapScripts::
	.byte 0

LeagueDesk::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_ge VAR_HOENN_STORY, 19, LeagueDesk_Notes
	goto_if_eq VAR_HOENN_STORY, 18, LeagueBook_Tower
	goto_if_lt VAR_HOENN_STORY, 17, LeagueBook_Harbor
	goto_if_not_defeated TRAINER_LEADER_ROXANNE, HoennRecord_RUSTBORO
	goto_if_not_defeated TRAINER_LEADER_BRAWLY, HoennRecord_DEWFORD
	goto_if_not_defeated TRAINER_LEADER_WATTSON, HoennRecord_MAUVILLE
	goto_if_not_defeated TRAINER_LEADER_FLANNERY, HoennRecord_LAVARIDGE
	goto_if_not_defeated TRAINER_LEADER_NORMAN, HoennRecord_PETALBURG
	goto_if_not_defeated TRAINER_LEADER_WINONA, HoennRecord_FORTREE
	goto_if_not_defeated TRAINER_LEADER_TATE_LIZA, HoennRecord_MOSSDEEP
	goto_if_not_defeated TRAINER_LEADER_JUAN, HoennRecord_SOOTOPOLIS
	goto_if_not_defeated TRAINER_ELITE_FOUR_SIDNEY, LeagueBook_Missing
	goto_if_not_defeated TRAINER_ELITE_FOUR_PHOEBE, LeagueBook_Missing
	goto_if_not_defeated TRAINER_ELITE_FOUR_GLACIA, LeagueBook_Missing
	goto_if_not_defeated TRAINER_ELITE_FOUR_DRAKE, LeagueBook_Missing
	goto_if_not_defeated TRAINER_LEADER_WALLACE, LeagueBook_Missing
	msgbox LeagueDesk_Register, MSGBOX_DEFAULT
	goto LeagueBook_End

LeagueDesk_Notes:
	msgbox LeagueDesk_Text, MSGBOX_DEFAULT
	goto LeagueBook_End

LeagueDesk_Register::
	.string "All wins confirmed! Sign the\nbook in the HALL OF FAME.$"

LeagueDesk_Text::
	.string "The halls hold notes left by\pchallengers. My favorite is\nthe one just before the final.$"
