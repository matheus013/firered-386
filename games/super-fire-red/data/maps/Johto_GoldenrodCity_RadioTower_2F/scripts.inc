Johto_GoldenrodCity_RadioTower_2F_MapScripts::
	.byte 0

Johto_GoldenrodCity_RadioTower_2F_Guide::
	goto_if_set FLAG_UNUSED_0x4AF, VioletTape_Play
	msgbox Johto_GoldenrodCity_RadioTower_2F_Text_Hint, MSGBOX_NPC
	end

VioletTape_Play:
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox VioletTape_Text_Intro, MSGBOX_DEFAULT
	playmoncry SPECIES_MAGIKARP, CRY_MODE_NORMAL
	waitmoncry
	msgbox VioletTape_Text_Question, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, VioletTape_Retry
	msgbox VioletTape_Text_Correct, MSGBOX_DEFAULT
	release
	end

VioletTape_Retry:
	msgbox VioletTape_Text_Retry, MSGBOX_DEFAULT
	release
	end

VioletTape_Text_Intro::
	.string "VIOLET sent your interview!\nListen past the splash…$"

VioletTape_Text_Question::
	.string "Was that a MAGIKARP?$"

VioletTape_Text_Correct::
	.string "Right! It jumped into the\nfisherman's bucket!\p"
	.string "Try the live quiz upstairs.\nListen for the next cry!$"

VioletTape_Text_Retry::
	.string "Too small for a GYARADOS!\nIt fit in a bucket.\p"
	.string "Talk to me to hear it again.$"

Johto_GoldenrodCity_RadioTower_2F_Text_Hint::
	.string "Listen before you answer.\nThe host plays a POKéMON cry.$"
