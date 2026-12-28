Hoenn_FarawayIsland_Entrance_MapScripts::
	.byte 0

Faraway_Return::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Faraway_Text_Return, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Faraway_Stay
	closemessage
	warp MAP_HOENN_SLATEPORT_CITY_HARBOR, 16, 12
	waitstate
	release
	end

Faraway_Text_Return::
	.string "Return to SLATEPORT HARBOR?$"
