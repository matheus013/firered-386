Johto_GoldenrodCity_RadioTower_3F_MapScripts::
	.byte 0

Johto_GoldenrodCity_RadioTower_3F_Quiz::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	playmoncry SPECIES_PIKACHU, CRY_MODE_NORMAL
	waitmoncry
	msgbox Johto_GoldenrodCity_RadioTower_3F_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Johto_GoldenrodCity_RadioTower_3F_Correct
	msgbox Johto_GoldenrodCity_RadioTower_3F_Text_TryAgain, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_RadioTower_3F_Correct::
	msgbox Johto_GoldenrodCity_RadioTower_3F_Text_Correct, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_RadioTower_3F_Text_Question::
	.string "Did you just hear a MEOWTH?$"

Johto_GoldenrodCity_RadioTower_3F_Text_TryAgain::
	.string "That was PIKACHU!\nWant to hear it again?$"

Johto_GoldenrodCity_RadioTower_3F_Text_Correct::
	.string "Right! PIKACHU is on the air\ntoday from GOLDENROD.$"
