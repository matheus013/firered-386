Hoenn_RustboroCity_PokemonSchool_MapScripts::
	.byte 0

Hoenn_RustboroCity_PokemonSchool_Teacher::
	lock
	faceplayer
	msgbox Hoenn_RustboroCity_PokemonSchool_Text_Quiz, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Hoenn_RustboroCity_PokemonSchool_Correct
	msgbox Hoenn_RustboroCity_PokemonSchool_Text_No, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_PokemonSchool_Correct::
	msgbox Hoenn_RustboroCity_PokemonSchool_Text_Yes, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_PokemonSchool_Student::
	msgbox Hoenn_RustboroCity_PokemonSchool_Text_Student, MSGBOX_NPC
	end

Hoenn_RustboroCity_PokemonSchool_Board::
	msgbox Hoenn_RustboroCity_PokemonSchool_Text_Board, MSGBOX_SIGN
	end

Hoenn_RustboroCity_PokemonSchool_Notes::
	msgbox Hoenn_RustboroCity_PokemonSchool_Text_Notes, MSGBOX_SIGN
	end

Hoenn_RustboroCity_PokemonSchool_Text_Quiz::
	.string "Can EARTHQUAKE hit your own\npartner in a Double Battle?$"

Hoenn_RustboroCity_PokemonSchool_Text_Yes::
	.string "Right! A partner can use\nPROTECT to avoid the hit.$"

Hoenn_RustboroCity_PokemonSchool_Text_No::
	.string "It can! A partner with LEVITATE\ncan avoid EARTHQUAKE.$"

Hoenn_RustboroCity_PokemonSchool_Text_Board::
	.string "A physical move uses Attack.\nA special move uses Sp. Atk.$"

Hoenn_RustboroCity_PokemonSchool_Text_Notes::
	.string "A Pokémon can train up to 252\nEVs in one stat, 510 in total.$"

Hoenn_RustboroCity_PokemonSchool_Text_Student::
	.string "In LILYCOVE, the MOVE DELETER\ncan help you forget a move.$"
