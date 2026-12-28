Hoenn_Route114_FossilManiacsTunnel_MapScripts::
	.byte 0

FossilDig_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox FossilDig_Text_Directions, MSGBOX_DEFAULT
	release
	end

FossilDig_Text_Directions::
	.string "Past this door, follow the tunnel\neast under the desert.\pThe rocks there are as old as\nthe ones in MT. MOON!$"
