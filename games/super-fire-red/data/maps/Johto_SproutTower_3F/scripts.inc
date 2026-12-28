Johto_SproutTower_3F_MapScripts::
	.byte 0

Johto_SproutTower_3F_Quiz::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Johto_SproutTower_3F_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Johto_SproutTower_3F_Correct
	msgbox Johto_SproutTower_3F_Text_TryAgain, MSGBOX_DEFAULT
	release
	end

Johto_SproutTower_3F_Correct::
	msgbox Johto_SproutTower_3F_Text_Correct, MSGBOX_DEFAULT
	release
	end

Johto_SproutTower_3F_Text_Question::
	.string "Can a FLYING move hit BELLSPROUT\nfor extra damage?$"

Johto_SproutTower_3F_Text_TryAgain::
	.string "Think of the leaves on its stem.\nIt is part GRASS.$"

Johto_SproutTower_3F_Text_Correct::
	.string "Yes! FLYING beats GRASS.\nThe wind can bend the stem.$"
