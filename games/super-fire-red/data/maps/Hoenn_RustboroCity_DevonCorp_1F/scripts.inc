Hoenn_RustboroCity_DevonCorp_1F_MapScripts::
	.byte 0

Hoenn_RustboroCity_DevonCorp_1F_Reception::
	lock
	faceplayer
	goto_if_eq VAR_HOENN_STORY, 4, Hoenn_Beacon_Open
	goto_if_eq VAR_HOENN_STORY, 5, Hoenn_Beacon_Dispatch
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

Hoenn_Beacon_Open::
	setvar VAR_HOENN_STORY, 5
Hoenn_Beacon_Dispatch::
	msgbox Hoenn_Beacon_Text_Dispatch, MSGBOX_DEFAULT
	release
	end

Hoenn_Beacon_Text_Dispatch::
	.string "Our beacon flashes twice. Tell\nthe engineer on the right at\pSTERN's shipyard in SLATEPORT.\nThe harbor needs that signal!$"
