Hoenn_LilycoveCity_ContestLobby_MapScripts::
	.byte 0

Hoenn_LilycoveCity_ContestLobby_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	msgbox Hoenn_LilycoveCity_ContestLobby_Text_Guide, MSGBOX_NPC
	end

Hoenn_LilycoveCity_ContestLobby_Text_Guide::
	.string "No contests today. Both doors\nlead to the rehearsal hall.$"
