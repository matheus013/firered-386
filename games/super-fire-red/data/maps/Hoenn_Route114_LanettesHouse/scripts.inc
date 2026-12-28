Hoenn_Route114_LanettesHouse_MapScripts::
	.byte 0

Hoenn_Route114_LanettesHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_SYS_PC_STORAGE_DISABLED, EventScript_PCDisabled
	msgbox Hoenn_Route114_LanettesHouse_Text_PC, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Hoenn_Route114_LanettesHouse_End
	special ShowPokemonStorageSystemPC
	waitstate
Hoenn_Route114_LanettesHouse_End::
	release
	end

Hoenn_Route114_LanettesHouse_Text_PC::
	.string "LANETTE: Would you like to use\nmy storage system?$"
