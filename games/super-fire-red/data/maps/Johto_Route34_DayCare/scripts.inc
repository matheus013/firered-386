Johto_Route34_DayCare_MapScripts::
	.byte 0

Johto_Route34_DayCare_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Johto_Route34_DayCare_Text_Link, MSGBOX_DEFAULT
	closemessage
	goto Route5_PokemonDayCare_EventScript_DaycareMan

Johto_Route34_DayCare_Text_Link::
	.string "We share our DAY CARE service\nwith ROUTE 5.$"
