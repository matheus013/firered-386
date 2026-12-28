Hoenn_Route111_OldLadysRestStop_MapScripts::
	.byte 0

Hoenn_Route111_OldLadysRestStop_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	msgbox Hoenn_Route111_OldLadysRestStop_Text_Guide, MSGBOX_NPC
	end

Hoenn_Route111_OldLadysRestStop_Text_Guide::
	.string "Need a place to heal? Go west\nto the Center in LAVARIDGE.$"
