Hoenn_RustboroCity_DevonCorp_1F_MapScripts::
	.byte 0

Hoenn_RustboroCity_DevonCorp_1F_Reception::
	lock
	faceplayer
Hoenn_RustboroCity_DevonCorp_1F_Reception_Lobby::
	msgbox Hoenn_RustboroCity_DevonCorp_1F_Text_Lobby, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_1F_Text_Lobby::
	.string "Friendship checks on 2F.\nEffort Ribbons on 3F.$"


Hoenn_RustboroCity_DevonCorp_1F_CoachGuide::
	lock
	faceplayer
Hoenn_RustboroCity_DevonCorp_1F_CoachGuide_Training::
	msgbox Hoenn_RustboroCity_DevonCorp_1F_Text_Training, MSGBOX_DEFAULT
	release
	end

Hoenn_RustboroCity_DevonCorp_1F_Text_Training::
	.string "Train EVs with the scientist\nat any HOENN Pokémon Center.$"
