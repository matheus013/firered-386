Hoenn_Route117_DayCare_MapScripts::
	.byte 0

Hoenn_Route117_DayCare_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Hoenn_Route117_DayCare_Text_Link, MSGBOX_DEFAULT
	closemessage
	goto Route5_PokemonDayCare_EventScript_DaycareMan

Hoenn_Route117_DayCare_Text_Link::
	.string "We share our DAY CARE service\nwith ROUTE 5.$"
