Hoenn_Route116_TunnelersRestHouse_MapScripts::
	.byte 0

Hoenn_Route116_TunnelersRestHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Hoenn_Route116_TunnelersRestHouse_Text_Guide, MSGBOX_DEFAULT
	release
	end

Hoenn_Route116_TunnelersRestHouse_Text_Guide::
	.string "Head east to RUSTURF TUNNEL.\nIt leads to VERDANTURF.$"
