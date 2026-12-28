Hoenn_Route114_FossilManiacsHouse_MapScripts::
	.byte 0

Hoenn_Route114_FossilManiacsHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Hoenn_Route114_FossilManiacsHouse_Text_Guide, MSGBOX_DEFAULT
	release
	end

Hoenn_Route114_FossilManiacsHouse_Text_Guide::
	.string "The dig is closed. To revive a\nfossil, try the lab on CINNABAR.$"
